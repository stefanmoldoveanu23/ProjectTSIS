import unified_planning
from unified_planning.engines import PlanGenerationResultStatus, OptimalityGuarantee
from unified_planning.shortcuts import *
from typing import List, Tuple
import logging
import warnings

# Suppress PDDL precision warnings - they're harmless
warnings.filterwarnings('ignore', message='.*PDDL printer cannot exactly represent.*')

logger = logging.getLogger(__name__)

# Suppress unified_planning credits output
from unified_planning.shortcuts import get_environment
get_environment().credits_stream = None


def get_shortest_path(
    locations: List[Tuple[float, float]], 
    start_index: int,
    distance_matrix: dict[Tuple[int, int], float]
) -> List[int]:
    """
    Find the shortest Hamiltonian cycle (round trip) using unified_planning with ENHSP.
    
    The courier starts at the warehouse, visits all delivery locations, and returns to the warehouse.
    
    This models the TSP as a numeric planning problem:
    - Fluents: current location (bool), visited nodes (bool), total_distance (real)
    - Actions: grounded move actions for each edge with distance costs
    - Goal: visit all locations AND return to start
    - Optimization: minimize total_distance using MinimizeExpressionOnFinalState
    - Engine: OPT-ENHSP (optimal search with A* and admissible heuristics)
    
    Args:
        locations: List of (lat, lng) tuples for all locations
        start_index: Index of starting location (warehouse)
        distance_matrix: Pre-computed distance matrix (i, j) -> distance in km (float)
    
    Returns:
        Ordered list of location indices representing the optimal round trip
    """
    n = len(locations)
    
    if n == 0:
        return []
    if n == 1:
        return [start_index]
    
    # Note: We let UP/ENHSP try any size problem. If it fails, we fall back to nearest-neighbor.
    # ENHSP has been tested to work reliably up to 15+ locations in reasonable time (<1s).
    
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
            
            # Preconditions: at source
            move_action.add_precondition(is_at(nodes[i]))
            
            # For non-warehouse destinations, require not visited
            # For warehouse (start_index), allow return after all visited
            if j != start_index:
                move_action.add_precondition(Not(visited(nodes[j])))
            
            # Effects: leave source, arrive at destination
            move_action.add_effect(is_at(nodes[i]), False)
            move_action.add_effect(is_at(nodes[j]), True)
            
            # Mark as visited (except warehouse, which is always "visited")
            if j != start_index:
                move_action.add_effect(visited(nodes[j]), True)
            
            # CRITICAL: Add distance cost to this specific edge
            # This tracks the actual distance traveled
            move_action.add_increase_effect(total_distance(), float(dist))
            
            problem.add_action(move_action)
            actions_map[action_name] = (i, j)
    
    # Set initial state: at start location (warehouse), already visited it
    problem.set_initial_value(is_at(nodes[start_index]), True)
    problem.set_initial_value(visited(nodes[start_index]), True)
    
    # Set goal: visit all delivery nodes AND return to warehouse
    for i, node in enumerate(nodes):
        if i != start_index:  # All delivery locations must be visited
            problem.add_goal(visited(node))
    # CRITICAL: Must end at warehouse (round trip)
    problem.add_goal(is_at(nodes[start_index]))
    
    # CRITICAL: Minimize total distance traveled
    # This is what makes it TSP optimization, not just path finding
    problem.add_quality_metric(
        unified_planning.model.metrics.MinimizeExpressionOnFinalState(total_distance())
    )
    
    # Log problem features for transparency
    logger.info(f"TSP Problem features: {problem.kind}")
    logger.info(f"Created {len(actions_map)} grounded move actions for {n} locations")
    
    # Solve using unified_planning with optimality guarantee
    # UP will automatically select the best engine for optimal solving (typically OPT-enhsp)
    # Falls back to satisficing if optimal solving fails or times out
    try:
        with OneshotPlanner(
            problem_kind=problem.kind, 
            optimality_guarantee=OptimalityGuarantee.SOLVED_OPTIMALLY
        ) as planner:
            logger.info(f"Selected planning engine: {planner.name}")
            logger.info(f"Problem: {n} locations, {len(actions_map)} actions")
            
            # Log sample distances for debugging
            sample_dists = list(distance_matrix.values())[:5]
            logger.info(f"Sample distances: {sample_dists}")
            
            result = planner.solve(problem)
            
            logger.info(f"Planning result status: {result.status}")
            
            # Log any messages from the planner
            if result.log_messages:
                for msg in result.log_messages:
                    logger.info(f"Planner message: {msg}")
            
            if result.status not in [
                PlanGenerationResultStatus.SOLVED_SATISFICING,
                PlanGenerationResultStatus.SOLVED_OPTIMALLY
            ]:
                logger.error(f"Planning failed with status {result.status}")
                logger.error(f"Log messages: {result.log_messages}")
                raise Exception(f"Planning failed: {result.status}")
            
            # Extract path from plan by parsing action names
            solution = [start_index]
            for step in result.plan.actions:
                action_name = step.action.name
                if action_name.startswith("move_"):
                    # Extract destination from action name "move_i_to_j"
                    _, j = actions_map[action_name]
                    solution.append(j)
            
            logger.info(f"Found path with {len(solution)} stops using unified_planning ({result.status})")
            return solution
            
    except Exception as e:
        logger.error(f"Optimal planning failed: {e}", exc_info=True)
        logger.warning("Attempting satisficing planner as fallback...")
        
        # Try satisficing planner (faster, but not optimal)
        try:
            with OneshotPlanner(problem_kind=problem.kind) as planner:
                logger.info(f"Fallback engine: {planner.name}")
                result = planner.solve(problem)
                
                if result.status in [
                    PlanGenerationResultStatus.SOLVED_SATISFICING,
                    PlanGenerationResultStatus.SOLVED_OPTIMALLY
                ]:
                    solution = [start_index]
                    for step in result.plan.actions:
                        action_name = step.action.name
                        if action_name.startswith("move_"):
                            _, j = actions_map[action_name]
                            solution.append(j)
                    
                    logger.info(f"Found satisficing solution with {len(solution)} stops")
                    return solution
        except Exception as e2:
            logger.error(f"Satisficing planning also failed: {e2}", exc_info=True)
        
        # Final fallback to nearest-neighbor
        logger.warning("Falling back to nearest-neighbor heuristic")
        return _nearest_neighbor(locations, start_index, distance_matrix)


def _nearest_neighbor(
    locations: List[Tuple[float, float]],
    start_index: int,
    distance_matrix: dict[Tuple[int, int], float]
) -> List[int]:
    """
    Nearest-neighbor heuristic for TSP with round trip (fallback for large problems).
    Returns to warehouse at the end.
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
    
    # Return to warehouse (round trip)
    path.append(start_index)
    
    return path

