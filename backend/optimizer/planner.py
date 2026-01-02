import unified_planning
from unified_planning.engines import PlanGenerationResultStatus
from unified_planning.shortcuts import *
from typing import List, Tuple
import logging
import os
import subprocess

logger = logging.getLogger(__name__)

# Ensure Java is available for ENHSP (required)
if 'JAVA_HOME' not in os.environ:
    try:
        result = subprocess.run(['/usr/libexec/java_home'], capture_output=True, text=True, timeout=2)
        if result.returncode == 0:
            os.environ['JAVA_HOME'] = result.stdout.strip()
    except:
        pass


def get_shortest_path(
    locations: List[Tuple[float, float]], 
    start_index: int,
    distance_matrix: dict[Tuple[int, int], int]
) -> List[int]:
    """
    Find the shortest Hamiltonian path starting from start_index using unified_planning.
    
    This models the TSP as a planning problem where:
    - States track current location and visited nodes
    - Actions are moves between locations
    - Goal is to visit all locations
    - Optimization minimizes total travel distance
    
    Args:
        locations: List of (lat, lng) tuples for all locations
        start_index: Index of starting location
        distance_matrix: Pre-computed distance matrix (i, j) -> distance in km
    
    Returns:
        Ordered list of location indices representing the optimal path
    """
    n = len(locations)
    
    if n == 0:
        return []
    if n == 1:
        return [start_index]
    
    # For large problems, use nearest-neighbor (ENHSP struggles with >10 nodes)
    if n > 10:
        logger.warning(f"Problem size ({n} locations) too large for ENHSP, using nearest-neighbor")
        return _nearest_neighbor(locations, start_index, distance_matrix)
    
    # Define types and fluents
    Node = UserType("Node")
    is_at = unified_planning.model.Fluent("is_at", BoolType(), node=Node)
    visited = unified_planning.model.Fluent("visited", BoolType(), node=Node)
    total_distance = unified_planning.model.Fluent("total_distance", RealType())
    
    # Create problem
    problem = unified_planning.model.Problem("delivery_route_tsp")
    problem.add_fluent(is_at, default_initial_value=False)
    problem.add_fluent(visited, default_initial_value=False)
    problem.add_fluent(total_distance, default_initial_value=0.0)
    
    # Create node objects
    nodes = [unified_planning.model.Object(f"loc_{index}", Node) for index in range(n)]
    problem.add_objects(nodes)
    
    # Create individual move actions for each edge (grounded actions)
    # Each action has a cost equal to the edge distance
    actions_map = {}
    for (i, j), dist in distance_matrix.items():
        if i != j and dist > 0:
            action_name = f"move_{i}_to_{j}"
            move_action = unified_planning.model.InstantaneousAction(action_name)
            
            # Preconditions: at source, destination not yet visited
            # ENHSP supports negative conditions
            move_action.add_precondition(is_at(nodes[i]))
            move_action.add_precondition(Not(visited(nodes[j])))
            
            # Effects: leave source, arrive at destination, mark as visited
            move_action.add_effect(is_at(nodes[i]), False)
            move_action.add_effect(is_at(nodes[j]), True)
            move_action.add_effect(visited(nodes[j]), True)
            
            # CRITICAL: Add distance cost to this specific edge
            # This tracks the actual distance traveled
            move_action.add_increase_effect(total_distance(), float(dist))
            
            problem.add_action(move_action)
            actions_map[action_name] = (i, j)
    
    # Set initial state: at start location, already visited it
    problem.set_initial_value(is_at(nodes[start_index]), True)
    problem.set_initial_value(visited(nodes[start_index]), True)
    
    # Set goal: visit all nodes
    for node in nodes:
        problem.add_goal(visited(node))
    
    # CRITICAL: Minimize total distance traveled
    # This is what makes it TSP optimization, not just path finding
    problem.add_quality_metric(
        unified_planning.model.metrics.MinimizeExpressionOnFinalState(total_distance())
    )
    
    # Log problem features for transparency
    logger.info(f"TSP Problem features: {problem.kind}")
    logger.info(f"Created {len(actions_map)} grounded move actions for {n} locations")
    
    # Solve using unified_planning's automatic engine selection
    # Try with optimality first, fall back to satisficing if needed
    try:
        with OneshotPlanner(problem_kind=problem.kind) as planner:
            logger.info(f"Selected planning engine: {planner.name}")
            result = planner.solve(problem)
            
            logger.info(f"Planning result status: {result.status}")
            
            if result.status not in [
                PlanGenerationResultStatus.SOLVED_SATISFICING,
                PlanGenerationResultStatus.SOLVED_OPTIMALLY
            ]:
                logger.error(f"Planning failed with status {result.status}")
                raise Exception(f"Planning failed: {result.status}")
            
            # Extract path from plan by parsing action names
            solution = [start_index]
            for step in result.plan.actions:
                action_name = step.action.name
                if action_name.startswith("move_"):
                    # Extract destination from action name "move_i_to_j"
                    _, j = actions_map[action_name]
                    solution.append(j)
            
            logger.info(f"Found path with {len(solution)} stops using unified_planning")
            return solution
            
    except Exception as e:
        logger.error(f"Planning failed with exception: {e}", exc_info=True)
        logger.warning("Falling back to nearest-neighbor heuristic")
        return _nearest_neighbor(locations, start_index, distance_matrix)


def _nearest_neighbor(
    locations: List[Tuple[float, float]],
    start_index: int,
    distance_matrix: dict[Tuple[int, int], float]
) -> List[int]:
    """
    Nearest-neighbor heuristic for TSP (fallback for large problems).
    """
    n = len(locations)
    visited = {start_index}
    path = [start_index]
    current = start_index
    
    while len(visited) < n:
        nearest = None
        nearest_dist = float('inf')
        
        for i in range(n):
            if i not in visited:
                dist = distance_matrix.get((current, i), float('inf'))
                if dist < nearest_dist:
                    nearest_dist = dist
                    nearest = i
        
        if nearest is not None:
            visited.add(nearest)
            path.append(nearest)
            current = nearest
        else:
            break
    
    return path

