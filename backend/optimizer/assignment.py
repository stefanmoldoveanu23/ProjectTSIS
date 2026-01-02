from typing import List, Dict
from models.schemas import PackageResponse, CourierResponse, PackageStatus, CourierStatus
from utils.distance import haversine_distance
import random


def assign_packages_to_couriers(
    packages: List[PackageResponse], 
    couriers: List[CourierResponse],
    mode: str = "optimized"
) -> Dict[str, List[str]]:
    """
    Assign packages to couriers based on capacity and proximity.
    
    Args:
        packages: List of pending packages
        couriers: List of available couriers
        mode: "optimized" for greedy assignment, "naive" for round-robin
    
    Returns:
        Dictionary mapping courier_id to list of package_ids
    """
    if mode == "naive":
        return _naive_assignment(packages, couriers)
    else:
        return _optimized_assignment(packages, couriers)


def _optimized_assignment(
    packages: List[PackageResponse], 
    couriers: List[CourierResponse]
) -> Dict[str, List[str]]:
    """
    Greedy assignment based on capacity constraints and proximity to warehouse.
    """
    # Filter only available couriers
    available_couriers = [c for c in couriers if c.status == CourierStatus.AVAILABLE]
    
    if not available_couriers:
        return {}
    
    # Initialize assignment
    assignment: Dict[str, List[str]] = {courier.id: [] for courier in available_couriers}
    courier_loads: Dict[str, float] = {courier.id: 0.0 for courier in available_couriers}
    
    # Group packages by warehouse for single-depot couriers
    packages_by_warehouse: Dict[str, List[PackageResponse]] = {}
    for pkg in packages:
        if pkg.status == PackageStatus.PENDING:
            if pkg.warehouse_id not in packages_by_warehouse:
                packages_by_warehouse[pkg.warehouse_id] = []
            packages_by_warehouse[pkg.warehouse_id].append(pkg)
    
    # First pass: Assign packages to single-depot couriers from their home warehouse
    for courier in available_couriers:
        if not courier.cross_warehouse_enabled:
            warehouse_packages = packages_by_warehouse.get(courier.home_warehouse_id, [])
            
            # Sort packages by weight (smaller first for better bin packing)
            warehouse_packages.sort(key=lambda p: p.weight)
            
            for pkg in warehouse_packages:
                if courier_loads[courier.id] + pkg.weight <= courier.max_capacity:
                    assignment[courier.id].append(pkg.id)
                    courier_loads[courier.id] += pkg.weight
    
    # Collect unassigned packages
    assigned_package_ids = {pkg_id for pkg_list in assignment.values() for pkg_id in pkg_list}
    unassigned_packages = [pkg for pkg in packages if pkg.id not in assigned_package_ids]
    
    # Second pass: Assign remaining packages to cross-warehouse couriers
    cross_warehouse_couriers = [c for c in available_couriers if c.cross_warehouse_enabled]
    
    if cross_warehouse_couriers and unassigned_packages:
        # Sort packages by weight
        unassigned_packages.sort(key=lambda p: p.weight)
        
        for pkg in unassigned_packages:
            # Find courier with capacity and closest to package warehouse
            best_courier = None
            best_distance = float('inf')
            
            for courier in cross_warehouse_couriers:
                if courier_loads[courier.id] + pkg.weight <= courier.max_capacity:
                    # Calculate distance from courier's current/home location to package warehouse
                    courier_loc = courier.current_location or courier.home_warehouse_id
                    # For simplicity, we'll just check capacity here
                    # In a real system, you'd look up warehouse location
                    if courier_loads[courier.id] < best_distance:
                        best_distance = courier_loads[courier.id]
                        best_courier = courier
            
            if best_courier:
                assignment[best_courier.id].append(pkg.id)
                courier_loads[best_courier.id] += pkg.weight
    
    # Remove couriers with no assignments
    assignment = {k: v for k, v in assignment.items() if v}
    
    return assignment


def _naive_assignment(
    packages: List[PackageResponse], 
    couriers: List[CourierResponse]
) -> Dict[str, List[str]]:
    """
    Simple round-robin assignment ignoring capacity and proximity.
    """
    available_couriers = [c for c in couriers if c.status == CourierStatus.AVAILABLE]
    
    if not available_couriers:
        return {}
    
    assignment: Dict[str, List[str]] = {courier.id: [] for courier in available_couriers}
    pending_packages = [pkg for pkg in packages if pkg.status == PackageStatus.PENDING]
    
    # Shuffle for randomness
    random.shuffle(pending_packages)
    
    # Round-robin assignment
    for i, pkg in enumerate(pending_packages):
        courier = available_couriers[i % len(available_couriers)]
        assignment[courier.id].append(pkg.id)
    
    return assignment

