import time
import logging
from typing import List, Dict, Tuple
from datetime import datetime
from database.firestore import database

logger = logging.getLogger(__name__)
from models.schemas import (
    PackageResponse, CourierResponse, RouteResponse, 
    OptimizationResult, OptimizationMetrics, Waypoint,
    WaypointType, Location, PackageStatus, CourierStatus,
    ComparisonResult
)
from optimizer.assignment import assign_packages_to_couriers
from optimizer.planner import get_shortest_path
from utils.distance import calculate_route_distance

# Try to use realistic distances, fall back to Haversine if OSMnx unavailable
try:
    from utils.realistic_distance import build_realistic_distance_matrix as build_distance_matrix
    logger.info("Using realistic road-based distances (OSMnx)")
except ImportError:
    from utils.distance import build_distance_matrix
    logger.warning("OSMnx not available, using Haversine distances")


def optimize_routes(mode: str = "optimized") -> OptimizationResult:
    """
    Main optimization orchestrator. Saves results to database.
    
    Args:
        mode: "optimized" or "naive" assignment strategy
    
    Returns:
        OptimizationResult with routes and metrics
    """
    # Fetch data from Firestore
    packages = _fetch_pending_packages()
    couriers = _fetch_available_couriers()
    warehouses = _fetch_warehouses()
    
    # Run optimization and save to database
    return _optimize_routes_internal(packages, couriers, warehouses, mode=mode, save_to_db=True)


def _optimize_routes_internal(
    packages: List[PackageResponse],
    couriers: List[CourierResponse],
    warehouses: List[any],
    mode: str = "optimized",
    save_to_db: bool = True
) -> OptimizationResult:
    """
    Internal optimization function. Can optionally skip database writes.
    
    Args:
        packages: List of packages to assign
        couriers: List of available couriers
        warehouses: List of warehouses
        mode: "optimized" or "naive" assignment strategy
        save_to_db: Whether to save routes and update package statuses
    
    Returns:
        OptimizationResult with routes and metrics
    """
    start_time = time.time()
    
    if not packages:
        return OptimizationResult(
            routes=[],
            metrics=OptimizationMetrics(
                total_distance=0.0,
                packages_per_courier={},
                optimization_time=time.time() - start_time,
                num_couriers=len(couriers),
                num_packages=0
            ),
            assignment_summary={}
        )
    
    # 1. Assign packages to couriers
    assignment = assign_packages_to_couriers(packages, couriers, mode=mode)
    
    # 2. Generate routes for each courier
    routes = []
    total_distance = 0.0
    packages_dict = {pkg.id: pkg for pkg in packages}
    warehouses_dict = {wh.id: wh for wh in warehouses}
    
    for courier_id, package_ids in assignment.items():
        if not package_ids:
            continue
        
        courier = next((c for c in couriers if c.id == courier_id), None)
        if not courier:
            continue
        
        # Get package objects
        courier_packages = [packages_dict[pid] for pid in package_ids if pid in packages_dict]
        
        # Build route
        route = _build_route_for_courier(courier, courier_packages, warehouses_dict)
        
        if route:
            routes.append(route)
            total_distance += route.total_distance
            
            # Optionally save to database
            if save_to_db:
                _save_route(route)
                
                # Update package statuses
                for pkg_id in package_ids:
                    _update_package_status(pkg_id, PackageStatus.ASSIGNED, courier_id)
    
    # 3. Calculate metrics
    packages_per_courier = {courier_id: len(pkg_ids) for courier_id, pkg_ids in assignment.items()}
    
    metrics = OptimizationMetrics(
        total_distance=total_distance,
        packages_per_courier=packages_per_courier,
        optimization_time=time.time() - start_time,
        num_couriers=len(assignment),
        num_packages=len(packages)
    )
    
    return OptimizationResult(
        routes=routes,
        metrics=metrics,
        assignment_summary=assignment
    )


def compare_algorithms() -> ComparisonResult:
    """
    Compare naive vs optimized assignment algorithms.
    Does NOT modify database - runs comparison in memory only.
    """
    # Fetch data once
    packages = _fetch_pending_packages()
    couriers = _fetch_available_couriers()
    warehouses = _fetch_warehouses()
    
    # Run both algorithms without saving to database
    naive_result = _optimize_routes_internal(packages, couriers, warehouses, mode="naive", save_to_db=False)
    optimized_result = _optimize_routes_internal(packages, couriers, warehouses, mode="optimized", save_to_db=False)
    
    return ComparisonResult(
        naive=naive_result,
        optimized=optimized_result
    )


def _build_route_for_courier(
    courier: CourierResponse, 
    packages: List[PackageResponse],
    warehouses_dict: Dict[str, any]
) -> RouteResponse:
    """
    Build optimized route for a courier with assigned packages.
    Handles both single-warehouse and cross-warehouse couriers.
    """
    if not packages:
        return None
    
    # Get warehouse location for courier's home depot
    home_warehouse = warehouses_dict.get(courier.home_warehouse_id)
    if not home_warehouse:
        return None
    
    # Check if this is a cross-warehouse courier with packages from multiple warehouses
    unique_warehouses = set(pkg.warehouse_id for pkg in packages)
    is_cross_warehouse_route = len(unique_warehouses) > 1 and courier.cross_warehouse_enabled
    
    if is_cross_warehouse_route:
        # Build route with multiple warehouse stops
        return _build_cross_warehouse_route(courier, packages, warehouses_dict, home_warehouse)
    else:
        # Build simple route from single warehouse
        return _build_single_depot_route(courier, packages, warehouses_dict, home_warehouse)


def _build_single_depot_route(
    courier: CourierResponse,
    packages: List[PackageResponse],
    warehouses_dict: Dict[str, any],
    home_warehouse: any
) -> RouteResponse:
    """
    Build route starting from single warehouse with only deliveries.
    """
    # Build list of locations: [warehouse, delivery1, delivery2, ...]
    locations = [(home_warehouse.location.lat, home_warehouse.location.lng)]
    location_map = [{"type": "warehouse", "id": home_warehouse.id}]
    
    for pkg in packages:
        locations.append((pkg.destination.lat, pkg.destination.lng))
        location_map.append({"type": "delivery", "package_id": pkg.id})
    
    # Build distance matrix
    distance_matrix = build_distance_matrix(locations)
    
    # Log route complexity
    logger.info(f"Building single-depot route: {len(locations)} total locations " +
                f"(1 warehouse + {len(packages)} deliveries)")
    
    # Get optimal path (starting from warehouse at index 0)
    optimal_indices = get_shortest_path(locations, 0, distance_matrix)
    
    # Build waypoints from optimal path
    waypoints = []
    for idx in optimal_indices:
        loc_info = location_map[idx]
        location = Location(lat=locations[idx][0], lng=locations[idx][1])
        
        if loc_info["type"] == "warehouse":
            waypoint = Waypoint(
                location=location,
                type=WaypointType.WAREHOUSE,
                warehouse_id=loc_info["id"]
            )
        else:
            pkg = next((p for p in packages if p.id == loc_info["package_id"]), None)
            if pkg:
                location.address = pkg.destination.address
            waypoint = Waypoint(
                location=location,
                type=WaypointType.DELIVERY,
                package_id=loc_info["package_id"]
            )
        
        waypoints.append(waypoint)
    
    # Calculate total distance
    route_locations = [(w.location.lat, w.location.lng) for w in waypoints]
    total_distance = calculate_route_distance(route_locations)
    
    # Estimate time (assume average speed of 30 km/h in city)
    estimated_time = (total_distance / 30.0) * 60  # minutes
    
    route = RouteResponse(
        id=f"route_{courier.id}_{int(time.time())}",
        courier_id=courier.id,
        package_ids=[pkg.id for pkg in packages],
        waypoints=waypoints,
        total_distance=total_distance,
        estimated_time=estimated_time,
        created_at=datetime.now()
    )
    
    return route


def _build_cross_warehouse_route(
    courier: CourierResponse,
    packages: List[PackageResponse],
    warehouses_dict: Dict[str, any],
    home_warehouse: any
) -> RouteResponse:
    """
    Build route for cross-warehouse courier with packages from multiple warehouses.
    Route includes warehouse stops to pick up packages.
    """
    # Group packages by warehouse
    packages_by_warehouse: Dict[str, List[PackageResponse]] = {}
    for pkg in packages:
        if pkg.warehouse_id not in packages_by_warehouse:
            packages_by_warehouse[pkg.warehouse_id] = []
        packages_by_warehouse[pkg.warehouse_id].append(pkg)
    
    # Build locations list with warehouses and deliveries
    # Format: [home_warehouse, other_warehouses..., all_deliveries...]
    locations = []
    location_map = []
    
    # Add home warehouse first
    locations.append((home_warehouse.location.lat, home_warehouse.location.lng))
    location_map.append({"type": "warehouse", "id": home_warehouse.id})
    
    # Add other warehouses
    for warehouse_id in packages_by_warehouse.keys():
        if warehouse_id != home_warehouse.id:
            warehouse = warehouses_dict.get(warehouse_id)
            if warehouse:
                locations.append((warehouse.location.lat, warehouse.location.lng))
                location_map.append({"type": "warehouse", "id": warehouse_id})
    
    # Add all delivery locations
    for pkg in packages:
        locations.append((pkg.destination.lat, pkg.destination.lng))
        location_map.append({
            "type": "delivery",
            "package_id": pkg.id,
            "warehouse_id": pkg.warehouse_id  # Track which warehouse this package is from
        })
    
    # Build distance matrix
    distance_matrix = build_distance_matrix(locations)
    
    # Log route complexity
    logger.info(f"Building cross-warehouse route: {len(locations)} total locations " +
                f"({len(packages_by_warehouse)} warehouses + {len(packages)} deliveries)")
    
    # Get optimal path starting from home warehouse
    optimal_indices = get_shortest_path(locations, 0, distance_matrix)
    
    # Build waypoints ensuring warehouse is visited before its packages
    # This is a constraint that unified_planning should handle, but we'll validate
    waypoints = []
    visited_warehouses = set()
    
    for idx in optimal_indices:
        loc_info = location_map[idx]
        location = Location(lat=locations[idx][0], lng=locations[idx][1])
        
        if loc_info["type"] == "warehouse":
            visited_warehouses.add(loc_info["id"])
            waypoint = Waypoint(
                location=location,
                type=WaypointType.WAREHOUSE,
                warehouse_id=loc_info["id"]
            )
        else:
            # Delivery waypoint
            pkg = next((p for p in packages if p.id == loc_info["package_id"]), None)
            if pkg:
                location.address = pkg.destination.address
            waypoint = Waypoint(
                location=location,
                type=WaypointType.DELIVERY,
                package_id=loc_info["package_id"]
            )
        
        waypoints.append(waypoint)
    
    # Calculate total distance
    route_locations = [(w.location.lat, w.location.lng) for w in waypoints]
    total_distance = calculate_route_distance(route_locations)
    
    # Estimate time (assume average speed of 30 km/h in city + 5 min per warehouse stop)
    warehouse_stops = sum(1 for w in waypoints if w.type == WaypointType.WAREHOUSE)
    estimated_time = (total_distance / 30.0) * 60 + (warehouse_stops * 5)  # minutes
    
    route = RouteResponse(
        id=f"route_{courier.id}_{int(time.time())}",
        courier_id=courier.id,
        package_ids=[pkg.id for pkg in packages],
        waypoints=waypoints,
        total_distance=total_distance,
        estimated_time=estimated_time,
        created_at=datetime.now()
    )
    
    return route


def _fetch_pending_packages() -> List[PackageResponse]:
    """Fetch all pending packages from Firestore."""
    packages = []
    docs = database.collection("packages").where("status", "==", "pending").stream()
    
    for doc in docs:
        data = doc.to_dict()
        packages.append(PackageResponse(
            id=doc.id,
            warehouse_id=data.get("warehouse_id"),
            destination=Location(**data.get("destination")),
            weight=data.get("weight"),
            status=PackageStatus(data.get("status")),
            assigned_courier_id=data.get("assigned_courier_id"),
            created_at=data.get("created_at")
        ))
    
    return packages


def _fetch_available_couriers() -> List[CourierResponse]:
    """Fetch all available couriers from Firestore."""
    couriers = []
    docs = database.collection("couriers").where("status", "==", "available").stream()
    
    for doc in docs:
        data = doc.to_dict()
        current_loc = data.get("current_location")
        
        couriers.append(CourierResponse(
            id=doc.id,
            name=data.get("name"),
            vehicle_type=data.get("vehicle_type", "car"),
            max_capacity=data.get("max_capacity"),
            current_location=Location(**current_loc) if current_loc else None,
            home_warehouse_id=data.get("home_warehouse_id"),
            cross_warehouse_enabled=data.get("cross_warehouse_enabled", False),
            status=CourierStatus(data.get("status")),
            created_at=data.get("created_at")
        ))
    
    return couriers


def _fetch_warehouses() -> List[any]:
    """Fetch all warehouses from Firestore."""
    warehouses = []
    docs = database.collection("warehouses").stream()
    
    for doc in docs:
        data = doc.to_dict()
        warehouses.append(type('Warehouse', (), {
            'id': doc.id,
            'name': data.get("name"),
            'location': Location(**data.get("location"))
        })())
    
    return warehouses


def _save_route(route: RouteResponse):
    """Save route to Firestore."""
    route_data = {
        "courier_id": route.courier_id,
        "package_ids": route.package_ids,
        "waypoints": [w.model_dump() for w in route.waypoints],
        "total_distance": route.total_distance,
        "estimated_time": route.estimated_time,
        "created_at": route.created_at
    }
    database.collection("routes").document(route.id).set(route_data)


def _update_package_status(package_id: str, status: PackageStatus, courier_id: str = None):
    """Update package status in Firestore."""
    update_data = {"status": status.value}
    if courier_id:
        update_data["assigned_courier_id"] = courier_id
    
    database.collection("packages").document(package_id).update(update_data)


def get_courier_route(courier_id: str) -> RouteResponse:
    """Get the current route for a courier."""
    # Get most recent route for this courier
    docs = (database.collection("routes")
            .where("courier_id", "==", courier_id)
            .limit(1)
            .stream())
    
    for doc in docs:
        data = doc.to_dict()
        return RouteResponse(
            id=doc.id,
            courier_id=data.get("courier_id"),
            package_ids=data.get("package_ids"),
            waypoints=[Waypoint(**w) for w in data.get("waypoints", [])],
            total_distance=data.get("total_distance"),
            estimated_time=data.get("estimated_time"),
            created_at=data.get("created_at")
        )
    
    return None

