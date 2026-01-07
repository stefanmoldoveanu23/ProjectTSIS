"""
Seed script to populate Firestore with sample data for testing.
Run with: python seed_data.py
"""
from models.package_models import NewPackage
from utils.firestore import database
from datetime import datetime

from utils import seeder
from models.courier_models import NewCourier
from models.warehouse_models import NewWarehouse

# Bucharest coordinates for realistic demo data
WAREHOUSES = [
    {
        "name": "Depozit Nord",
        "location": {
            "lat": 44.4804,
            "lng": 26.0963,
            "address": "Șoseaua București-Ploiești 42-44"
        }
    },
    {
        "name": "Depozit Sud",
        "location": {
            "lat": 44.3805,
            "lng": 26.1134,
            "address": "Strada Progresului 151"
        }
    },
    {
        "name": "Depozit Centru",
        "location": {
            "lat": 44.4268,
            "lng": 26.1025,
            "address": "Bulevardul Unirii 1"
        }
    }
]

COURIERS = [
    {
        "name": "Ion Popescu",
        "email": "ipopescu@projecttsis.com",
        "vehicle_type": "motorcycle",
        "max_capacity": 30.0,  # 30 kg - typical motorcycle delivery capacity
        "home_warehouse_id": None,  # Will be set to Nord
        "cross_warehouse_enabled": False,
        "status": "available"
    },
    {
        "name": "Maria Ionescu",
        "email": "mionescu@projecttsis.com",
        "vehicle_type": "car",
        "max_capacity": 200.0,  # 200 kg - typical car trunk capacity
        "home_warehouse_id": None,  # Will be set to Sud
        "cross_warehouse_enabled": False,
        "status": "available"
    },
    {
        "name": "Andrei Georgescu",
        "email": "ageorgescu@projecttsis.com",
        "vehicle_type": "van",
        "max_capacity": 1000.0,  # 1000 kg - 1 ton delivery van
        "home_warehouse_id": None,  # Will be set to Centru
        "cross_warehouse_enabled": False,
        "status": "available"
    },
    {
        "name": "Elena Dumitrescu",
        "email": "edumitrescu@projecttsis.com",
        "vehicle_type": "van",
        "max_capacity": 1000.0,  # 1 ton van
        "home_warehouse_id": None,  # Will be set to Nord
        "cross_warehouse_enabled": True,  # Can pick from multiple warehouses
        "status": "available"
    },
    {
        "name": "Mihai Constantinescu",
        "email": "mconstantinescu@projecttsis.com",
        "vehicle_type": "car",
        "max_capacity": 200.0,  # 200 kg car
        "home_warehouse_id": None,  # Will be set to Sud
        "cross_warehouse_enabled": True,  # Can pick from multiple warehouses
        "status": "available"
    }
]

# Delivery destinations around Bucharest
PACKAGES = [
    # Nord warehouse packages
    {"warehouse_idx": 0, "destination": {"lat": 44.4895, "lng": 26.0889, "address": "Piața Victoriei 1"}, "weight": 2.5},
    {"warehouse_idx": 0, "destination": {"lat": 44.4722, "lng": 26.0844, "address": "Strada Aviatorilor 23"}, "weight": 3.2},
    {"warehouse_idx": 0, "destination": {"lat": 44.4656, "lng": 26.1028, "address": "Bulevardul Aviatorilor 56"}, "weight": 1.8},
    {"warehouse_idx": 0, "destination": {"lat": 44.4901, "lng": 26.1234, "address": "Șoseaua Kiseleff 10"}, "weight": 4.1},
    {"warehouse_idx": 0, "destination": {"lat": 44.4778, "lng": 26.0678, "address": "Strada Polona 45"}, "weight": 2.0},
    {"warehouse_idx": 0, "destination": {"lat": 44.4612, "lng": 26.0945, "address": "Calea Dorobanți 89"}, "weight": 3.5},
    
    # Sud warehouse packages
    {"warehouse_idx": 1, "destination": {"lat": 44.3912, "lng": 26.1289, "address": "Drumul Gazarului 47"}, "weight": 5.2},
    {"warehouse_idx": 1, "destination": {"lat": 44.3756, "lng": 26.0978, "address": "Strada Olteniței 125"}, "weight": 2.8},
    {"warehouse_idx": 1, "destination": {"lat": 44.3889, "lng": 26.1456, "address": "Bulevardul Metalurgiei 90"}, "weight": 3.9},
    {"warehouse_idx": 1, "destination": {"lat": 44.3678, "lng": 26.1123, "address": "Strada Giurgiului 234"}, "weight": 1.5},
    {"warehouse_idx": 1, "destination": {"lat": 44.3823, "lng": 26.1345, "address": "Drumul Fermei 78"}, "weight": 4.3},
    
    # Centru warehouse packages
    {"warehouse_idx": 2, "destination": {"lat": 44.4361, "lng": 26.1028, "address": "Strada Lipscani 15"}, "weight": 1.2},
    {"warehouse_idx": 2, "destination": {"lat": 44.4323, "lng": 26.1067, "address": "Calea Victoriei 120"}, "weight": 2.1},
    {"warehouse_idx": 2, "destination": {"lat": 44.4289, "lng": 26.0889, "address": "Bulevardul Regina Elisabeta 5"}, "weight": 3.7},
    {"warehouse_idx": 2, "destination": {"lat": 44.4401, "lng": 26.0960, "address": "Strada Batiștei 12"}, "weight": 2.9},
    {"warehouse_idx": 2, "destination": {"lat": 44.4355, "lng": 26.1123, "address": "Bulevardul Carol I 34"}, "weight": 1.6},
    {"warehouse_idx": 2, "destination": {"lat": 44.4267, "lng": 26.0945, "address": "Strada Ion Brezoianu 8"}, "weight": 4.5},
    
    # Additional packages for cross-warehouse testing
    {"warehouse_idx": 0, "destination": {"lat": 44.4534, "lng": 26.1189, "address": "Piața Romană 6"}, "weight": 2.3},
    {"warehouse_idx": 1, "destination": {"lat": 44.3945, "lng": 26.1201, "address": "Strada Splaiul Unirii 160"}, "weight": 3.1},
    {"warehouse_idx": 2, "destination": {"lat": 44.4412, "lng": 26.0878, "address": "Strada Academiei 28"}, "weight": 1.9},
]


def clear_collections():
    """Clear existing data from collections (creates collections if they don't exist)."""
    print("Clearing existing data...")
    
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
    """Seed warehouse data."""
    print("\nSeeding warehouses...")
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
    """Seed courier data."""
    print("\nSeeding couriers...")
    courier_ids = []
    
    # Assign home warehouses
    COURIERS[0]["home_warehouse_id"] = warehouse_ids[0]  # Nord
    COURIERS[1]["home_warehouse_id"] = warehouse_ids[1]  # Sud
    COURIERS[2]["home_warehouse_id"] = warehouse_ids[2]  # Centru
    COURIERS[3]["home_warehouse_id"] = warehouse_ids[0]  # Nord (cross-warehouse)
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
        cross_warehouse = " (cross-warehouse)" if courier["cross_warehouse_enabled"] else ""
        print(f"  ✓ Created: {courier['name']}{cross_warehouse} (ID: {courier_id})")
    
    return courier_ids


def seed_packages(warehouse_ids):
    """Seed package data."""
    print("\nSeeding packages...")
    package_ids = []
    
    for pkg in PACKAGES:
        data = {
            "warehouse_id": warehouse_ids[pkg["warehouse_idx"]],
            "destination": pkg["destination"],
            "weight": pkg["weight"],
            "created_at": datetime.now()
        }
        package_ids.append(seeder.seed_package(NewPackage.model_validate(data)).id)
    
    print(f"  ✓ Created {len(package_ids)} packages")
    return package_ids


def main():
    """Main seeding function."""
    print("=" * 60)
    print("SEEDING DATABASE WITH SAMPLE DATA")
    print("=" * 60)
    
    # Clear existing data
    clear_collections()
    
    # Seed data
    warehouse_ids = seed_warehouses()
    courier_ids = seed_couriers(warehouse_ids)
    package_ids = seed_packages(warehouse_ids)
    
    print("\n" + "=" * 60)
    print("SEEDING COMPLETE!")
    print("=" * 60)
    print(f"\nCreated:")
    print(f"  - {len(warehouse_ids)} warehouses")
    print(f"  - {len(courier_ids)} couriers")
    print(f"  - {len(package_ids)} packages")
    print("\nYou can now:")
    print("  1. Start the backend: uvicorn main:app --reload")
    print("  2. Call POST /api/optimize to generate routes")
    print("  3. View routes in the frontend")
    print()


if __name__ == "__main__":
    from utils import seeder
    main()
    seeder.seed_test_users()

