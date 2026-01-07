import os
import sys

from models.package_models import NewPackage
from models.warehouse_models import NewWarehouse
from services.package_service import add_package
from services.user_service import add_user, create_user
from services.warehouse_service import add_warehouse
from models.user_models import NewUser
from models.manager_models import NewManager
from models.courier_models import NewCourier
from utils.firestore import database
from google.cloud import firestore

def seed_user(user: NewUser):
    try:
        user_entry = user.into_entry()
        user_entry.email_code = None

        return add_user(user_entry)
    except Exception as e:
        print("Error seeding user:", e)

def seed_warehouse(warehouse: NewWarehouse):
    try:
        return add_warehouse(warehouse)
    except Exception as e:
        print("Error seeding warehouse:", e)

def seed_package(package: NewPackage):
    try:
        return add_package(package.into_entry())
    except Exception as e:
        print("Error seeding package:", e)

def seed_admin():
    admin = NewUser(
        name="admin",
        email=os.environ.get("EMAIL_ADDRESS"),
        password=os.environ.get("ADMIN_PASSWORD"),
    )

    seed_user(admin)

def seed_test_users():
    """Seed test manager and courier users for easy testing."""
    print("\n👥 Creating test users...")
    sys.stdout.flush()
    
    # Get first warehouse for test courier
    warehouses = database.collection("warehouses").limit(1).get()
    if not warehouses:
        print("⚠️  No warehouses found, skipping test courier creation")
        return
    
    warehouse_id = warehouses[0].id
    
    # Test Admin
    test_admin = NewUser(
        name="Test Admin",
        email="admin@test.com",
        password="TestPass123!"
    )
    
    # Test Manager
    test_manager = NewManager(
        name="Test Manager",
        email="manager@test.com",
        password="TestPass123!"
    )
    
    # Test Courier
    test_courier = NewCourier(
        name="Test Courier",
        email="courier@test.com",
        password="TestPass123!",
        vehicle_type="car",
        max_capacity=200.0,
        home_warehouse_id=warehouse_id,
        cross_warehouse_enabled=False
    )
    
    # Helper to ensure user is ready (created or verified if exists)
    def ensure_user(user_data, email, user_type_name):
        try:
            create_user(user_data)
            print(f"  ✓ Test {user_type_name} created (email: {email}, password: TestPass123!)")
        except Exception as e:
            error_msg = str(e).lower()
            if "already exists" in error_msg or "already registered" in error_msg:
                print(f"  ℹ️  Test {user_type_name} already exists (email: {email})")
            else:
                print(f"  ⚠️  Failed to create {user_type_name}: {e}")
                return  # Skip verification removal if creation failed unexpectedly
        
        # Always ensure email verification is removed for test users
        user_docs = database.collection("users").where("email", "==", email).get()
        if user_docs:
            email_code = user_docs[0].to_dict().get("email_code")
            if email_code:
                database.collection("users").document(user_docs[0].id).update({
                    "email_code": firestore.DELETE_FIELD
                })
                print(f"     → Email verification removed")
    
    ensure_user(test_admin, "admin@test.com", "Admin")
    ensure_user(test_manager, "manager@test.com", "Manager")
    ensure_user(test_courier, "courier@test.com", "Courier")
    
    print("✅ Test users seeding completed!")
    sys.stdout.flush()
