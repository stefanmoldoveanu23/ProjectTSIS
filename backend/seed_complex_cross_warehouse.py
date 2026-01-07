"""
Complex seed script for testing cross-warehouse functionality at scale.

This script creates:
- 3 warehouses (Nord, Sud, Centru)
- 5 couriers (2 single-warehouse, 3 cross-warehouse)
- 24 packages distributed across all warehouses

Expected scenarios:
1. Single-warehouse couriers only pick from their home warehouse
2. Cross-warehouse couriers can pick from multiple warehouses
3. Multiple routes with varying complexity

Run with: python seed_complex_cross_warehouse.py
"""
from models.package_models import NewPackage
from utils.firestore import database
from datetime import datetime
from utils import seeder

from models.warehouse_models import NewWarehouse
from models.courier_models import NewCourier

# Three warehouses across Bucharest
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
    },
    {
        "name": "Warehouse Centru",
        "location": {
            "lat": 44.4268,
            "lng": 26.1025,
            "address": "Bulevardul Unirii 1"
        }
    }
]

# Mix of single-warehouse and cross-warehouse couriers
COURIERS = [
    # Single-warehouse couriers
    {
        "name": "Ion Popescu (Nord Only)",
        "email": "ipopescu@projecttsis.com",
        "vehicle_type": "motorcycle",
        "max_capacity": 30.0,
        "home_warehouse_id": None,  # Will be set to Nord
        "cross_warehouse_enabled": False,
        "status": "available"
    },
    {
        "name": "Maria Ionescu (Sud Only)",
        "email": "mionescu@projecttsis.com",
        "vehicle_type": "car",
        "max_capacity": 200.0,
        "home_warehouse_id": None,  # Will be set to Sud
        "cross_warehouse_enabled": False,
        "status": "available"
    },
    # Cross-warehouse couriers
    {
        "name": "Elena Dumitrescu (Cross-Warehouse Van)",
        "email": "edumitrescu@projecttsis.com",
        "vehicle_type": "van",
        "max_capacity": 1000.0,
        "home_warehouse_id": None,  # Will be set to Nord
        "cross_warehouse_enabled": True,
        "status": "available"
    },
    {
        "name": "Andrei Georgescu (Cross-Warehouse Car)",
        "email": "ageorgescu@projecttsis.com",
        "vehicle_type": "car",
        "max_capacity": 200.0,
        "home_warehouse_id": None,  # Will be set to Centru
        "cross_warehouse_enabled": True,
        "status": "available"
    },
    {
        "name": "Mihai Constantinescu (Cross-Warehouse Van)",
        "email": "mconstantinescu@projecttsis.com",
        "vehicle_type": "van",
        "max_capacity": 1000.0,
        "home_warehouse_id": None,  # Will be set to Sud
        "cross_warehouse_enabled": True,
        "status": "available"
    }
]

# 24 packages distributed across all warehouses
# 8 packages per warehouse
PACKAGES = [
    # Nord warehouse packages (8)
    {"warehouse_idx": 0, "destination": {"lat": 44.4534, "lng": 26.1189, "address": "Piața Romană 6"}, "weight": 5.0},
    {"warehouse_idx": 0, "destination": {"lat": 44.4378, "lng": 26.0969, "address": "Piața Victoriei 1"}, "weight": 8.0},
    {"warehouse_idx": 0, "destination": {"lat": 44.4601, "lng": 26.0974, "address": "Șoseaua Kiseleff 10"}, "weight": 3.5},
    {"warehouse_idx": 0, "destination": {"lat": 44.4726, "lng": 26.0820, "address": "Strada Aviatorilor 8"}, "weight": 6.2},
    {"warehouse_idx": 0, "destination": {"lat": 44.4489, "lng": 26.0833, "address": "Calea Dorobanți 5"}, "weight": 4.8},
    {"warehouse_idx": 0, "destination": {"lat": 44.4421, "lng": 26.0965, "address": "Bulevardul Magheru 28"}, "weight": 7.1},
    {"warehouse_idx": 0, "destination": {"lat": 44.4662, "lng": 26.1043, "address": "Strada Polona 12"}, "weight": 2.9},
    {"warehouse_idx": 0, "destination": {"lat": 44.4512, "lng": 26.1123, "address": "Strada Lizeanu 15"}, "weight": 5.5},
    
    # Sud warehouse packages (8)
    {"warehouse_idx": 1, "destination": {"lat": 44.4012, "lng": 26.1225, "address": "Piața Unirii 1"}, "weight": 6.0},
    {"warehouse_idx": 1, "destination": {"lat": 44.3922, "lng": 26.1211, "address": "Bulevardul Carol I 11"}, "weight": 7.0},
    {"warehouse_idx": 1, "destination": {"lat": 44.3856, "lng": 26.1034, "address": "Strada Splaiul Independenței 313"}, "weight": 4.2},
    {"warehouse_idx": 1, "destination": {"lat": 44.3978, "lng": 26.1089, "address": "Bulevardul Libertății 20"}, "weight": 8.5},
    {"warehouse_idx": 1, "destination": {"lat": 44.4089, "lng": 26.1156, "address": "Strada Știrbei Vodă 104"}, "weight": 3.7},
    {"warehouse_idx": 1, "destination": {"lat": 44.3912, "lng": 26.1289, "address": "Strada Mihai Vodă 22"}, "weight": 6.8},
    {"warehouse_idx": 1, "destination": {"lat": 44.4023, "lng": 26.0978, "address": "Calea Rahovei 266"}, "weight": 5.3},
    {"warehouse_idx": 1, "destination": {"lat": 44.3845, "lng": 26.1156, "address": "Strada Nerva Traian 3"}, "weight": 4.9},
    
    # Centru warehouse packages (8)
    {"warehouse_idx": 2, "destination": {"lat": 44.4321, "lng": 26.1034, "address": "Strada Lipscani 63"}, "weight": 3.2},
    {"warehouse_idx": 2, "destination": {"lat": 44.4289, "lng": 26.0989, "address": "Calea Victoriei 155"}, "weight": 7.8},
    {"warehouse_idx": 2, "destination": {"lat": 44.4156, "lng": 26.1123, "address": "Bulevardul Regina Elisabeta 5"}, "weight": 5.6},
    {"warehouse_idx": 2, "destination": {"lat": 44.4234, "lng": 26.0912, "address": "Strada Batiștei 12"}, "weight": 4.1},
    {"warehouse_idx": 2, "destination": {"lat": 44.4378, "lng": 26.1089, "address": "Strada Ion Câmpineanu 11"}, "weight": 6.5},
    {"warehouse_idx": 2, "destination": {"lat": 44.4189, "lng": 26.1045, "address": "Strada Academiei 28"}, "weight": 3.9},
    {"warehouse_idx": 2, "destination": {"lat": 44.4312, "lng": 26.1156, "address": "Strada Sf. Vineri 4"}, "weight": 8.2},
    {"warehouse_idx": 2, "destination": {"lat": 44.4267, "lng": 26.0934, "address": "Strada Știrbei Vodă 39"}, "weight": 5.1},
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
    print("\n🚗 Creating couriers...")
    courier_ids = []
    
    # Assign home warehouses
    COURIERS[0]["home_warehouse_id"] = warehouse_ids[0]  # Nord
    COURIERS[1]["home_warehouse_id"] = warehouse_ids[1]  # Sud
    COURIERS[2]["home_warehouse_id"] = warehouse_ids[0]  # Nord (cross-warehouse)
    COURIERS[3]["home_warehouse_id"] = warehouse_ids[2]  # Centru (cross-warehouse)
    COURIERS[4]["home_warehouse_id"] = warehouse_ids[1]  # Sud (cross-warehouse)
    
    for courier in COURIERS:
        data = {
            **courier,
            "current_location": None,
            "created_at": datetime.now(),
            "password": "SeedPassword10!"
        }
        courier_id = seeder.seed_user(NewCourier.model_validate(data))

        courier_ids.append(courier_id)
        cross_label = " (cross-warehouse)" if courier["cross_warehouse_enabled"] else ""
        print(f"  ✓ {courier['name']}{cross_label}")
        print(f"    - Vehicle: {courier['vehicle_type']}, Capacity: {courier['max_capacity']} kg")
    
    return courier_ids


def seed_packages(warehouse_ids):
    """Create packages in Firestore."""
    print("\n📦 Creating packages...")
    package_ids = []
    
    packages_by_warehouse = {0: [], 1: [], 2: []}
    
    for pkg in PACKAGES:
        warehouse_id = warehouse_ids[pkg["warehouse_idx"]]
        data = {
            "warehouse_id": warehouse_id,
            "destination": pkg["destination"],
            "weight": pkg["weight"],
            "created_at": datetime.now()
        }

        package_ids.append(seeder.seed_package(NewPackage.model_validate(data)).id)
        packages_by_warehouse[pkg["warehouse_idx"]].append(pkg)
    
    print(f"  Total: {len(package_ids)} packages created")
    for idx, warehouse in enumerate(WAREHOUSES):
        count = len(packages_by_warehouse[idx])
        total_weight = sum(p["weight"] for p in packages_by_warehouse[idx])
        print(f"  - {warehouse['name']}: {count} packages ({total_weight:.1f} kg)")
    
    return package_ids


def main():
    """Main seeding function."""
    print("=" * 80)
    print("COMPLEX CROSS-WAREHOUSE TEST SEED SCRIPT")
    print("=" * 80)
    
    # Clear existing data
    clear_database()
    
    # Seed new data
    warehouse_ids = seed_warehouses()
    courier_ids = seed_couriers(warehouse_ids)
    package_ids = seed_packages(warehouse_ids)
    
    print("\n" + "=" * 80)
    print("✅ SEEDING COMPLETE!")
    print("=" * 80)
    print(f"\nCreated:")
    print(f"  - {len(warehouse_ids)} warehouses")
    print(f"  - {len(courier_ids)} couriers (2 single-warehouse, 3 cross-warehouse)")
    print(f"  - {len(package_ids)} packages")
    
    print("\n📋 EXPECTED BEHAVIOR:")
    print("  Single-warehouse couriers:")
    print("    - Ion (Nord): Will only pick from Nord warehouse")
    print("    - Maria (Sud): Will only pick from Sud warehouse")
    print("\n  Cross-warehouse couriers:")
    print("    - Elena (Nord home): Can pick from Nord, Sud, and Centru")
    print("    - Andrei (Centru home): Can pick from all warehouses")
    print("    - Mihai (Sud home): Can pick from all warehouses")
    print("\n  Routes should show:")
    print("    - Single-warehouse: Home → Deliveries → Home")
    print("    - Cross-warehouse: Home → Deliveries → Other Warehouse(s) → Deliveries → Home")
    
    print("\n🚀 Next steps:")
    print("  1. Run optimization: POST http://localhost:8000/api/optimize")
    print("  2. View routes in the frontend")
    print("  3. Verify cross-warehouse couriers have ORANGE warehouse pickup markers")
    print("\n")


if __name__ == "__main__":
    from utils import seeder
    main()
    seeder.seed_test_users()

