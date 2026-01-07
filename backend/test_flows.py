"""
Integration test script to verify main application flows.
Run with: python test_flows.py
"""

import sys
import logging
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_imports():
    """Test that all required modules can be imported."""
    logger.info("Testing imports...")
    
    try:
        from database.firestore import database
        logger.info("✓ Firebase connection imported")
        
        from models.schemas import (
            WarehouseCreate, PackageCreate, CourierCreate,
            PackageResponse, CourierResponse, OptimizationResult
        )
        logger.info("✓ Pydantic models imported")
        
        from optimizer.planner import get_shortest_path
        logger.info("✓ TSP planner imported")
        
        from optimizer.assignment import assign_packages_to_couriers
        logger.info("✓ Assignment algorithm imported")
        
        from optimizer.engine import optimize_routes, compare_algorithms
        logger.info("✓ Optimization engine imported")
        
        from utils.distance import haversine_distance, build_distance_matrix
        logger.info("✓ Distance utilities imported")
        
        return True
    except ImportError as e:
        logger.error(f"✗ Import failed: {e}")
        return False


def test_distance_calculations():
    """Test Haversine distance calculations."""
    logger.info("\nTesting distance calculations...")
    
    try:
        from utils.distance import haversine_distance, build_distance_matrix
        
        # Test Haversine (Bucharest coordinates - verified from Google Maps)
        # Piața Victoriei to Piața Romană
        dist = haversine_distance(44.4518, 26.0832, 44.4458, 26.0990)
        logger.info(f"Distance Piața Victoriei to Piața Romană: {dist:.2f} km")
        
        if 1.0 < dist < 2.0:  # Real straight-line distance is ~1.4 km
            logger.info("✓ Haversine calculation looks correct")
        else:
            logger.warning(f"⚠ Distance seems off: {dist:.2f} km")
        
        # Test distance matrix (corrected Bucharest coordinates)
        locations = [
            (44.4268, 26.1025),  # Piața Unirii
            (44.4458, 26.0990),  # Piața Romană
            (44.4518, 26.0832),  # Piața Victoriei
        ]
        matrix = build_distance_matrix(locations)
        
        logger.info(f"Distance matrix size: {len(matrix)} entries")
        logger.info(f"Sample: (0,1) = {matrix[(0,1)]} km, (1,2) = {matrix[(1,2)]} km")
        
        if len(matrix) == 9 and all(isinstance(v, int) for v in matrix.values()):
            logger.info("✓ Distance matrix built correctly")
            return True
        else:
            logger.error("✗ Distance matrix has issues")
            return False
            
    except Exception as e:
        logger.error(f"✗ Distance calculation test failed: {e}")
        return False


def test_tsp_solver():
    """Test unified_planning TSP solver."""
    logger.info("\nTesting TSP solver with unified_planning...")
    
    try:
        from optimizer.planner import get_shortest_path
        from utils.distance import build_distance_matrix
        
        # Simple 4-location test (corrected Bucharest coordinates)
        locations = [
            (44.4268, 26.1025),  # Start: Piața Unirii
            (44.4458, 26.0990),  # Piața Romană
            (44.4518, 26.0832),  # Piața Victoriei
            (44.4672, 26.0978),  # Arcul de Triumf
        ]
        
        distance_matrix = build_distance_matrix(locations)
        
        logger.info("Running unified_planning TSP solver...")
        path = get_shortest_path(locations, 0, distance_matrix)
        
        logger.info(f"Found path: {path}")
        logger.info(f"Path length: {len(path)} stops")
        
        # Verify path properties
        if len(path) == len(locations):
            logger.info("✓ Path visits all locations")
        else:
            logger.error(f"✗ Path incomplete: {len(path)} vs {len(locations)}")
            return False
        
        if path[0] == 0:
            logger.info("✓ Path starts at correct location")
        else:
            logger.error(f"✗ Path starts at wrong location: {path[0]}")
            return False
        
        if len(set(path)) == len(path):
            logger.info("✓ No duplicate visits")
        else:
            logger.error("✗ Path has duplicate visits")
            return False
        
        # Calculate total distance
        total_dist = sum(
            distance_matrix[(path[i], path[i+1])] 
            for i in range(len(path)-1)
        )
        logger.info(f"Total path distance: {total_dist} km")
        
        logger.info("✓ TSP solver works correctly")
        return True
        
    except Exception as e:
        logger.error(f"✗ TSP solver test failed: {e}", exc_info=True)
        return False


def test_assignment_algorithm():
    """Test package-to-courier assignment."""
    logger.info("\nTesting assignment algorithm...")
    
    try:
        from optimizer.assignment import assign_packages_to_couriers
        from models.schemas import PackageResponse, CourierResponse, Location, PackageStatus, CourierStatus
        
        # Create test data
        packages = [
            PackageResponse(
                id=f"pkg_{i}",
                warehouse_id="wh_1",
                destination=Location(lat=44.4 + i*0.01, lng=26.1 + i*0.01),
                weight=2.0 + i,
                status=PackageStatus.PENDING,
                created_at=datetime.now()
            )
            for i in range(5)
        ]
        
        couriers = [
            CourierResponse(
                id="courier_1",
                name="Test Courier 1",
                max_capacity=10.0,
                home_warehouse_id="wh_1",
                cross_warehouse_enabled=False,
                status=CourierStatus.AVAILABLE,
                created_at=datetime.now()
            ),
            CourierResponse(
                id="courier_2",
                name="Test Courier 2",
                max_capacity=15.0,
                home_warehouse_id="wh_1",
                cross_warehouse_enabled=False,
                status=CourierStatus.AVAILABLE,
                created_at=datetime.now()
            ),
        ]
        
        # Test optimized assignment
        assignment = assign_packages_to_couriers(packages, couriers, mode="optimized")
        
        logger.info(f"Assignment result: {assignment}")
        
        total_assigned = sum(len(pkgs) for pkgs in assignment.values())
        logger.info(f"Total packages assigned: {total_assigned}/{len(packages)}")
        
        if total_assigned > 0:
            logger.info("✓ Assignment algorithm works")
            return True
        else:
            logger.error("✗ No packages assigned")
            return False
            
    except Exception as e:
        logger.error(f"✗ Assignment test failed: {e}", exc_info=True)
        return False


def test_pydantic_models():
    """Test Pydantic model validation."""
    logger.info("\nTesting Pydantic models...")
    
    try:
        from models.schemas import (
            Location, PackageCreate, CourierCreate,
            PackageStatus, CourierStatus
        )
        
        # Test Location
        loc = Location(lat=44.4268, lng=26.1025, address="Piața Unirii")
        logger.info(f"✓ Location model: {loc.lat}, {loc.lng}")
        
        # Test PackageCreate
        pkg = PackageCreate(
            warehouse_id="wh_1",
            destination=loc,
            weight=2.5
        )
        logger.info(f"✓ PackageCreate model: {pkg.weight} kg")
        
        # Test invalid weight
        try:
            invalid_pkg = PackageCreate(
                warehouse_id="wh_1",
                destination=loc,
                weight=-1.0  # Should fail validation
            )
            logger.error("✗ Validation should have failed for negative weight")
            return False
        except Exception:
            logger.info("✓ Validation correctly rejects negative weight")
        
        # Test CourierCreate
        courier = CourierCreate(
            name="Test Courier",
            max_capacity=20.0,
            home_warehouse_id="wh_1",
            cross_warehouse_enabled=False
        )
        logger.info(f"✓ CourierCreate model: {courier.name}")
        
        logger.info("✓ All Pydantic models work correctly")
        return True
        
    except Exception as e:
        logger.error(f"✗ Pydantic model test failed: {e}")
        return False


def main():
    """Run all tests."""
    logger.info("=" * 60)
    logger.info("INTEGRATION TEST SUITE")
    logger.info("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Distance Calculations", test_distance_calculations),
        ("Pydantic Models", test_pydantic_models),
        ("Assignment Algorithm", test_assignment_algorithm),
        ("TSP Solver (unified_planning)", test_tsp_solver),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            logger.error(f"Test '{name}' crashed: {e}", exc_info=True)
            results.append((name, False))
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {name}")
    
    logger.info("=" * 60)
    logger.info(f"Results: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("✓ ALL TESTS PASSED")
        return 0
    else:
        logger.error(f"✗ {total - passed} TESTS FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(main())

