"""
Test suite for realistic features: OSMnx distances, vehicle types, ENHSP integration.
Run this to verify the complete system works as documented.
"""
import sys
from datetime import datetime
from models.schemas import CourierResponse, CourierStatus, VehicleType
from optimizer.planner import get_shortest_path
from utils.distance import build_distance_matrix

# Suppress UP credits for cleaner output
import unified_planning as up
up.shortcuts.get_environment().credits_stream = None


def test_enhsp_small_problem():
    """Test 1: ENHSP works for small problems (≤10 locations)"""
    print("\n" + "="*60)
    print("TEST 1: ENHSP for Small Problems")
    print("="*60)
    
    # 5 locations in Bucharest
    locations = [
        (44.4268, 26.1025),  # Piața Unirii
        (44.4458, 26.0990),  # Piața Victoriei
        (44.4518, 26.0832),  # Arcul de Triumf
        (44.4356, 26.1025),  # Universitate
        (44.4400, 26.0900),  # Romană
    ]
    
    matrix = build_distance_matrix(locations)
    
    try:
        path = get_shortest_path(locations, 0, matrix)
        assert len(path) == 5, f"Expected 5 stops, got {len(path)}"
        assert path[0] == 0, "Should start at index 0"
        assert len(set(path)) == 5, "Should visit all locations once"
        
        print(f"✓ ENHSP successfully solved 5-location TSP")
        print(f"  Path: {path}")
        return True
    except Exception as e:
        print(f"✗ FAILED: {e}")
        return False


def test_enhsp_edge_case():
    """Test 2: ENHSP at maximum capacity (10 locations)"""
    print("\n" + "="*60)
    print("TEST 2: ENHSP at Maximum Capacity (10 locations)")
    print("="*60)
    
    # Generate 10 locations
    locations = [(44.42 + i*0.01, 26.10 + i*0.005) for i in range(10)]
    matrix = build_distance_matrix(locations)
    
    try:
        path = get_shortest_path(locations, 0, matrix)
        assert len(path) == 10, f"Expected 10 stops, got {len(path)}"
        
        print(f"✓ ENHSP successfully solved 10-location TSP")
        print(f"  Path length: {len(path)}")
        return True
    except Exception as e:
        print(f"✗ FAILED: {e}")
        return False


def test_fallback_large_problem():
    """Test 3: Fallback works for large problems (>10 locations)"""
    print("\n" + "="*60)
    print("TEST 3: Fallback for Large Problems (15 locations)")
    print("="*60)
    
    # Generate 15 locations (exceeds ENHSP limit)
    locations = [(44.42 + i*0.01, 26.10 + i*0.005) for i in range(15)]
    matrix = build_distance_matrix(locations)
    
    try:
        path = get_shortest_path(locations, 0, matrix)
        assert len(path) == 15, f"Expected 15 stops, got {len(path)}"
        
        print(f"✓ Fallback successfully handled 15-location problem")
        print(f"  Path length: {len(path)}")
        print(f"  Note: Used nearest-neighbor heuristic (ENHSP limit exceeded)")
        return True
    except Exception as e:
        print(f"✗ FAILED: {e}")
        return False


def test_vehicle_types():
    """Test 4: Vehicle types are properly defined"""
    print("\n" + "="*60)
    print("TEST 4: Vehicle Types")
    print("="*60)
    
    try:
        # Test all vehicle types
        motorcycle = CourierResponse(
            id="test_1",
            name="Test Motorcycle",
            vehicle_type=VehicleType.MOTORCYCLE,
            max_capacity=30.0,
            home_warehouse_id="wh_1",
            cross_warehouse_enabled=False,
            status=CourierStatus.AVAILABLE,
            created_at=datetime.now()
        )
        
        car = CourierResponse(
            id="test_2",
            name="Test Car",
            vehicle_type=VehicleType.CAR,
            max_capacity=200.0,
            home_warehouse_id="wh_1",
            cross_warehouse_enabled=False,
            status=CourierStatus.AVAILABLE,
            created_at=datetime.now()
        )
        
        van = CourierResponse(
            id="test_3",
            name="Test Van",
            vehicle_type=VehicleType.VAN,
            max_capacity=1000.0,
            home_warehouse_id="wh_1",
            cross_warehouse_enabled=False,
            status=CourierStatus.AVAILABLE,
            created_at=datetime.now()
        )
        
        print(f"✓ Motorcycle: {motorcycle.vehicle_type} ({motorcycle.max_capacity} kg)")
        print(f"✓ Car: {car.vehicle_type} ({car.max_capacity} kg)")
        print(f"✓ Van: {van.vehicle_type} ({van.max_capacity} kg)")
        
        return True
    except Exception as e:
        print(f"✗ FAILED: {e}")
        return False


def test_realistic_distances():
    """Test 5: Distance calculations are realistic"""
    print("\n" + "="*60)
    print("TEST 5: Realistic Distances")
    print("="*60)
    
    # Two well-known Bucharest locations
    piata_unirii = (44.4268, 26.1025)
    piata_victoriei = (44.4458, 26.0990)
    
    matrix = build_distance_matrix([piata_unirii, piata_victoriei])
    distance = matrix[(0, 1)]
    
    # Realistic distance should be ~2-3 km (not straight-line 1.4 km)
    print(f"  Distance Piața Unirii → Piața Victoriei: {distance:.2f} km")
    
    if 1.5 <= distance <= 4.0:
        print(f"✓ Distance is realistic (1.5-4.0 km range)")
        return True
    else:
        print(f"⚠ Distance seems unrealistic (expected 1.5-4.0 km)")
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("REALISTIC FEATURES TEST SUITE")
    print("="*60)
    print("Testing: ENHSP, OSMnx, Vehicle Types, Fallbacks")
    print()
    
    results = []
    
    # Run all tests
    results.append(("ENHSP Small Problem", test_enhsp_small_problem()))
    results.append(("ENHSP Maximum Capacity", test_enhsp_edge_case()))
    results.append(("Fallback Large Problem", test_fallback_large_problem()))
    results.append(("Vehicle Types", test_vehicle_types()))
    results.append(("Realistic Distances", test_realistic_distances()))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print()
    print(f"Result: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED! System is working as documented.")
        sys.exit(0)
    else:
        print(f"\n⚠️  {total - passed} test(s) failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()

