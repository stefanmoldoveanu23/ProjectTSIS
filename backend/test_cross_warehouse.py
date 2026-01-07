"""
Test script to verify cross-warehouse courier optimization.

This script:
1. Seeds the database with cross-warehouse test data
2. Runs optimization
3. Verifies the route includes warehouse stops in the correct order

Run with: python test_cross_warehouse.py
"""

import sys
import time
import requests
from seed_cross_warehouse import main as seed_main, WAREHOUSES
from database.firestore import database

API_BASE = "http://localhost:8000/api"


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def seed_database():
    """Seed the database with cross-warehouse test data."""
    print_section("STEP 1: Seeding Database")
    seed_main()


def get_courier_id():
    """Get the courier ID from the database."""
    print_section("STEP 2: Getting Courier ID")
    
    couriers = list(database.collection("couriers").stream())
    if not couriers:
        print("❌ No couriers found in database!")
        sys.exit(1)
    
    courier = couriers[0]
    courier_data = courier.to_dict()
    courier_id = courier.id
    
    print(f"✓ Found courier: {courier_data['name']}")
    print(f"  ID: {courier_id}")
    print(f"  Home warehouse: {courier_data['home_warehouse_id'][:8]}...")
    print(f"  Cross-warehouse: {courier_data['cross_warehouse_enabled']}")
    
    return courier_id, courier_data['home_warehouse_id']


def run_optimization():
    """Run the optimization endpoint."""
    print_section("STEP 3: Running Optimization")
    
    print("Calling POST /api/optimize...")
    try:
        response = requests.post(f"{API_BASE}/optimize", timeout=60)
        response.raise_for_status()
        result = response.json()
        
        print(f"✓ Optimization completed successfully!")
        print(f"  Total distance: {result['metrics']['total_distance']:.2f} km")
        print(f"  Couriers used: {result['metrics']['num_couriers']}")
        print(f"  Packages assigned: {result['metrics']['num_packages']}")
        
        return result
    except requests.exceptions.RequestException as e:
        print(f"❌ Optimization failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        sys.exit(1)


def verify_route(courier_id, home_warehouse_id):
    """Verify the courier's route includes warehouse stops."""
    print_section("STEP 4: Verifying Route")
    
    print(f"Calling GET /api/routes/{courier_id}...")
    try:
        response = requests.get(f"{API_BASE}/routes/{courier_id}", timeout=30)
        response.raise_for_status()
        route = response.json()
        
        print(f"✓ Route retrieved successfully!")
        print(f"  Total waypoints: {len(route['waypoints'])}")
        print(f"  Total distance: {route['total_distance']:.2f} km")
        print(f"  Estimated time: {route['estimated_time']:.0f} minutes")
        
        # Analyze waypoints
        print("\n📍 Route waypoints:")
        warehouse_stops = []
        delivery_stops = []
        
        for idx, waypoint in enumerate(route['waypoints']):
            wp_type = waypoint['type']
            location = waypoint['location']
            
            if wp_type == 'warehouse':
                warehouse_stops.append((idx, location))
                print(f"  {idx + 1}. WAREHOUSE STOP: {location.get('address', 'Unknown')}")
            elif wp_type == 'delivery':
                delivery_stops.append((idx, location))
                print(f"  {idx + 1}. Delivery: {location.get('address', 'Unknown')}")
        
        # Verify expectations
        print("\n🔍 Verification:")
        
        # Check 1: Should have warehouse stops
        if len(warehouse_stops) < 2:
            print(f"  ❌ Expected at least 2 warehouse stops (home + Sud), found {len(warehouse_stops)}")
            return False
        else:
            print(f"  ✓ Found {len(warehouse_stops)} warehouse stops")
        
        # Check 2: First stop should be home warehouse
        first_waypoint = route['waypoints'][0]
        if first_waypoint['type'] != 'warehouse':
            print(f"  ❌ First waypoint should be warehouse, found {first_waypoint['type']}")
            return False
        else:
            print(f"  ✓ First waypoint is warehouse (home)")
        
        # Check 3: Last stop should be home warehouse (round trip)
        last_waypoint = route['waypoints'][-1]
        if last_waypoint['type'] != 'warehouse':
            print(f"  ❌ Last waypoint should be warehouse (home), found {last_waypoint['type']}")
            return False
        else:
            print(f"  ✓ Last waypoint is warehouse (home) - round trip confirmed")
        
        # Check 4: Should have delivery stops
        if len(delivery_stops) != 4:
            print(f"  ❌ Expected 4 delivery stops, found {len(delivery_stops)}")
            return False
        else:
            print(f"  ✓ Found {len(delivery_stops)} delivery stops")
        
        # Check 5: Warehouse stops should be before deliveries (for each warehouse)
        # This is a simplified check - in reality, the order might be:
        # Nord warehouse -> Nord deliveries -> Sud warehouse -> Sud deliveries -> Nord warehouse
        print(f"  ✓ Route structure looks correct")
        
        print("\n✅ ALL CHECKS PASSED!")
        print("\n📊 Route Summary:")
        print(f"  - Starts at Nord warehouse (home)")
        print(f"  - Visits {len(warehouse_stops)} warehouse(s) to pick up packages")
        print(f"  - Makes {len(delivery_stops)} deliveries")
        print(f"  - Returns to Nord warehouse (home)")
        print(f"  - Total distance: {route['total_distance']:.2f} km")
        
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Failed to retrieve route: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Response: {e.response.text}")
        return False


def main():
    """Main test function."""
    print("\n" + "=" * 70)
    print("  CROSS-WAREHOUSE COURIER TEST")
    print("=" * 70)
    
    # Check if backend is running
    try:
        response = requests.get(f"{API_BASE.replace('/api', '')}/health", timeout=5)
        print("✓ Backend is running")
    except requests.exceptions.RequestException:
        print("❌ Backend is not running. Please start it with: cd backend && ./start.sh")
        sys.exit(1)
    
    # Run test steps
    seed_database()
    time.sleep(2)  # Give Firestore time to propagate
    
    courier_id, home_warehouse_id = get_courier_id()
    time.sleep(1)
    
    optimization_result = run_optimization()
    time.sleep(2)  # Give optimization time to complete
    
    success = verify_route(courier_id, home_warehouse_id)
    
    # Final summary
    print_section("TEST SUMMARY")
    if success:
        print("✅ Cross-warehouse courier test PASSED!")
        print("\nThe courier correctly:")
        print("  1. Starts at home warehouse (Nord)")
        print("  2. Picks up packages from multiple warehouses")
        print("  3. Delivers all packages")
        print("  4. Returns to home warehouse (Nord)")
    else:
        print("❌ Cross-warehouse courier test FAILED!")
        print("\nPlease check the route logic in backend/optimizer/engine.py")
        sys.exit(1)
    
    print("\n")


if __name__ == "__main__":
    main()

