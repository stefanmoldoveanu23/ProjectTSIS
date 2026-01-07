"""
Seed script specifically for testing cross-warehouse courier functionality.

This script creates:
- 2 warehouses (Nord and Sud)
- 1 cross-warehouse courier (home: Nord)
- Packages from BOTH warehouses

Expected behavior:
- Courier should visit Nord warehouse first (home)
- Pick up packages from Nord
- Visit Sud warehouse to pick up packages
- Deliver all packages
- Return to Nord warehouse (home)

Run with: python seed_cross_warehouse.py
"""
from models.package_models import NewPackage
from utils.firestore import database
from datetime import datetime
from utils import seeder

from models.warehouse_models import NewWarehouse
from models.courier_models import NewCourier

# Two warehouses for cross-warehouse testing
WAREHOUSES = [
    {
        "name": "Warehouse Nord",
        "location": {
            "lat": 44.4804,
            "lng": 26.0963,
            "address": "Șoseaua București-Ploiești 42-44"
        }
    },
    {
        "name": "Warehouse Sud",
        "location": {
            "lat": 44.3805,
            "lng": 26.1134,
            "address": "Strada Progresului 151"
        }
    }
]

# One cross-warehouse courier
COURIERS = [
    {
        "name": "Cross-Warehouse Courier (Elena)",
        "email": "elena@projecttsis.com",
        "vehicle_type": "van",
        "max_capacity": 1000.0,  # 1 ton van - enough for all packages
        "home_warehouse_id": None,  # Will be set to Nord
        "cross_warehouse_enabled": True,
        "status": "available"
    }
]

# Packages from BOTH warehouses
# 2 packages from Nord, 2 packages from Sud
PACKAGES = [
    # Nord warehouse packages
    {"warehouse_idx": 0, "destination": {"lat": 44.4534, "lng": 26.1189, "address": "Piața Romană 6"}, "weight": 5.0},
    {"warehouse_idx": 0, "destination": {"lat": 44.4378, "lng": 26.0969, "address": "Piața Victoriei 1"}, "weight": 8.0},
    
    # Sud warehouse packages
    {"warehouse_idx": 1, "destination": {"lat": 44.4012, "lng": 26.1225, "address": "Piața Unirii 1"}, "weight": 6.0},
    {"warehouse_idx": 1, "destination": {"lat": 44.3922, "lng": 26.1211, "address": "Bulevardul Carol I 11"}, "weight": 7.0},
]


def clear_database():
    """Clear existing data from Firestore (creates collections if they don't exist)."""
    print("🗑️  Clearing existing data...")
    
    collections = ["warehouses", "packages", "users", "routes"]
    for collection_name in collections:
        try:
            docs = database.collection(collection_name).stream()
            count = 0
            for doc in docs:
                doc.reference.delete()
                count += 1
            print(f"  ✓ Cleared {count} documents from {collection_name}")
        except Exception as e:
            print(f"  ℹ️  Collection '{collection_name}' doesn't exist yet (will be created)")


def seed_warehouses():
    """Create warehouses in Firestore."""
    print("\n📦 Creating warehouses...")
    warehouse_ids = []
    
    for warehouse in WAREHOUSES:
        data = {
            **warehouse,
            "created_at": datetime.now()
        }
        warehouse_id = seeder.seed_warehouse(NewWarehouse.model_validate(data)).id
        warehouse_ids.append(warehouse_id)
        print(f"  ✓ Created: {warehouse['name']} (ID: {warehouse_id})")
    
    return warehouse_ids


def seed_couriers(warehouse_ids):
    """Create couriers in Firestore."""
    print("\n🚗 Creating cross-warehouse courier...")
    courier_ids = []
    
    # Set home warehouse to Nord (first warehouse)
    COURIERS[0]["home_warehouse_id"] = warehouse_ids[0]
    
    for courier in COURIERS:
        data = {
            **courier,
            "current_location": None,
            "created_at": datetime.now(),
            "password": "SeedPassword10!"
        }
        courier_id = seeder.seed_user(NewCourier.model_validate(data))

        courier_ids.append(courier_id)
        print(f"  ✓ Created: {courier['name']}")
        print(f"    - Home: {courier['home_warehouse_id'][:8]}... (Nord)")
        print(f"    - Cross-warehouse: {courier['cross_warehouse_enabled']}")
        print(f"    - Capacity: {courier['max_capacity']} kg")
    
    return courier_ids


def seed_packages(warehouse_ids):
    """Create packages in Firestore."""
    print("\n📦 Creating packages from BOTH warehouses...")
    package_ids = []
    
    for pkg in PACKAGES:
        warehouse_id = warehouse_ids[pkg["warehouse_idx"]]
        warehouse_name = WAREHOUSES[pkg["warehouse_idx"]]["name"]
        
        data = {
            "warehouse_id": warehouse_id,
            "destination": pkg["destination"],
            "weight": pkg["weight"],
            "created_at": datetime.now()
        }
        package_ids.append(seeder.seed_package(NewPackage.model_validate(data)).id)
        print(f"  ✓ Package from {warehouse_name}: {pkg['weight']} kg -> {pkg['destination']['address']}")
    
    print(f"\n  Total: {len(package_ids)} packages")
    print(f"  - {sum(1 for p in PACKAGES if p['warehouse_idx'] == 0)} from Nord")
    print(f"  - {sum(1 for p in PACKAGES if p['warehouse_idx'] == 1)} from Sud")
    
    return package_ids


def main():
    """Main seeding function."""
    print("=" * 70)
    print("CROSS-WAREHOUSE TEST SEED SCRIPT")
    print("=" * 70)
    
    # Clear existing data
    clear_database()
    
    # Seed new data
    warehouse_ids = seed_warehouses()
    courier_ids = seed_couriers(warehouse_ids)
    package_ids = seed_packages(warehouse_ids)
    
    print("\n" + "=" * 70)
    print("✅ SEEDING COMPLETE!")
    print("=" * 70)
    print(f"\nCreated:")
    print(f"  - {len(warehouse_ids)} warehouses")
    print(f"  - {len(courier_ids)} cross-warehouse courier")
    print(f"  - {len(package_ids)} packages (from both warehouses)")
    
    print("\n📋 EXPECTED ROUTE BEHAVIOR:")
    print("  1. Start at Nord warehouse (home)")
    print("  2. Pick up 2 packages from Nord (13 kg total)")
    print("  3. Travel to Sud warehouse")
    print("  4. Pick up 2 packages from Sud (13 kg total)")
    print("  5. Deliver all 4 packages")
    print("  6. Return to Nord warehouse (home)")
    
    print("\n🚀 Next steps:")
    print("  1. Run optimization: POST http://localhost:8000/api/optimize")
    print("  2. Check courier route: GET http://localhost:8000/api/optimize/courier/{courier_id}")
    print("  3. Verify route includes BOTH warehouse stops")
    print("\n")


if __name__ == "__main__":
    from utils import seeder
    main()
    seeder.seed_test_users()

