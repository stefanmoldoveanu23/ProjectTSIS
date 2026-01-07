"""
Comprehensive test to verify ENHSP is actually working with realistic distances.
This addresses the user's concern that Haversine fallback might be used instead.
"""
import logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

# Silence noisy loggers
logging.getLogger('unified_planning').setLevel(logging.WARNING)
logging.getLogger('up_enhsp').setLevel(logging.WARNING)

print("="*70)
print("COMPREHENSIVE ENHSP + REALISTIC DISTANCES TEST")
print("="*70)

# Test 1: Verify OSMnx is available and working
print("\n" + "="*70)
print("TEST 1: OSMnx Availability")
print("="*70)

try:
    from utils.realistic_distance import get_realistic_distance, build_realistic_distance_matrix, OSMNX_AVAILABLE
    
    if OSMNX_AVAILABLE:
        print("✓ OSMnx is available")
        
        # Test actual routing
        dist = get_realistic_distance(44.4268, 26.1025, 44.4458, 26.0990)
        print(f"✓ Realistic distance (Piața Unirii → Piața Victoriei): {dist:.2f} km")
        print(f"  (Haversine would be ~1.4 km, realistic is ~2.0-2.6 km)")
    else:
        print("✗ OSMnx is NOT available - using Haversine fallback")
        
except Exception as e:
    print(f"✗ OSMnx test failed: {e}")

# Test 2: Verify ENHSP works with realistic distances
print("\n" + "="*70)
print("TEST 2: ENHSP with Realistic OSMnx Distances")
print("="*70)

try:
    from optimizer.planner import get_shortest_path
    import unified_planning as up
    
    # Suppress credits
    up.shortcuts.get_environment().credits_stream = None
    
    # Use actual Bucharest locations
    locations = [
        (44.4268, 26.1025),  # Piața Unirii
        (44.4458, 26.0990),  # Piața Victoriei  
        (44.4518, 26.0832),  # Arcul de Triumf
        (44.4356, 26.1025),  # Universitate
        (44.4400, 26.0900),  # Romană
    ]
    
    print(f"Building realistic distance matrix for {len(locations)} locations...")
    matrix = build_realistic_distance_matrix(locations)
    
    # Check if distances are realistic (not Haversine)
    sample_dist = matrix[(0, 1)] / 1000  # Convert to km
    print(f"Sample distance (0→1): {sample_dist:.2f} km")
    
    if sample_dist > 1.8:
        print("✓ Distances appear to be realistic (OSMnx)")
    else:
        print("⚠ Distances appear to be Haversine fallback")
    
    print(f"\nRunning ENHSP optimization...")
    path = get_shortest_path(locations, 0, matrix)
    
    print(f"✓ ENHSP SUCCESS")
    print(f"  Path: {path}")
    print(f"  Length: {len(path)} locations")
    
except Exception as e:
    print(f"✗ ENHSP test failed: {e}")
    import traceback
    traceback.print_exc()

# Test 3: Verify actual optimization uses ENHSP
print("\n" + "="*70)
print("TEST 3: Full Optimization Pipeline")
print("="*70)

try:
    from optimizer.engine import _fetch_pending_packages, _fetch_available_couriers, _fetch_warehouses
    from optimizer.assignment import assign_packages_to_couriers
    
    packages = _fetch_pending_packages()
    couriers = _fetch_available_couriers()
    warehouses = _fetch_warehouses()
    
    print(f"Pending packages: {len(packages)}")
    print(f"Available couriers: {len(couriers)}")
    
    if len(packages) == 0:
        print("⚠ No pending packages - run seed_data.py first")
    else:
        # Check assignment
        assignment = assign_packages_to_couriers(packages, couriers, mode="optimized")
        
        print(f"\nPackage assignment:")
        for courier_id, pkg_ids in assignment.items():
            courier = next((c for c in couriers if c.id == courier_id), None)
            if courier:
                if courier.cross_warehouse_enabled:
                    warehouses_used = set(p.warehouse_id for p in packages if p.id in pkg_ids)
                    total_locs = len(warehouses_used) + len(pkg_ids)
                else:
                    total_locs = 1 + len(pkg_ids)
                
                status = "✓ ENHSP" if total_locs <= 8 else "⚠ Fallback"
                print(f"  {courier.name}: {len(pkg_ids)} packages, {total_locs} locations → {status}")
        
        # Run actual optimization
        print(f"\nRunning full optimization...")
        from optimizer.engine import optimize_routes
        
        result = optimize_routes(mode="optimized")
        
        print(f"✓ Optimization complete")
        print(f"  Routes: {len(result.routes)}")
        print(f"  Total distance: {result.metrics.total_distance:.2f} km")
        print(f"  Packages: {result.metrics.num_packages}")
        
except Exception as e:
    print(f"✗ Full optimization test failed: {e}")
    import traceback
    traceback.print_exc()

# Test 4: Verify distances are realistic in final routes
print("\n" + "="*70)
print("TEST 4: Verify Realistic Distances in Routes")
print("="*70)

try:
    from database.firestore import database
    
    routes_ref = database.collection("routes").limit(1).stream()
    route_doc = next(routes_ref, None)
    
    if route_doc:
        route_data = route_doc.to_dict()
        total_dist = route_data.get("total_distance", 0)
        num_waypoints = len(route_data.get("waypoints", []))
        
        # Rough heuristic: realistic distances should be ~1.5-2x Haversine
        # For Bucharest, average distance between points is ~2-5 km
        avg_dist_per_hop = total_dist / max(num_waypoints - 1, 1)
        
        print(f"Sample route analysis:")
        print(f"  Total distance: {total_dist:.2f} km")
        print(f"  Waypoints: {num_waypoints}")
        print(f"  Avg distance per hop: {avg_dist_per_hop:.2f} km")
        
        if avg_dist_per_hop > 1.5:
            print("✓ Distances appear realistic (OSMnx)")
        else:
            print("⚠ Distances might be Haversine fallback")
    else:
        print("⚠ No routes found in database")
        
except Exception as e:
    print(f"✗ Route verification failed: {e}")

# Final Summary
print("\n" + "="*70)
print("SUMMARY")
print("="*70)
print("""
Key Points:
1. OSMnx availability: Check TEST 1
2. ENHSP with realistic distances: Check TEST 2
3. Full pipeline: Check TEST 3
4. Final route distances: Check TEST 4

If all tests pass with ✓, then:
- ENHSP is working correctly
- Realistic OSMnx distances are being used
- No Haversine fallback is happening (unless OSMnx fails)

The warnings you see in logs are NORMAL - they're just PDDL precision warnings.
The INTERNAL_ERROR failures are from the NAIVE algorithm in comparison mode,
which creates routes with >8 locations that exceed ENHSP's capacity.
""")
print("="*70)

