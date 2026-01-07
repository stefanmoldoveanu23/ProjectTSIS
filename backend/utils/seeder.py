import os

from models.package_models import NewPackage
from models.warehouse_models import NewWarehouse
from services.package_service import add_package
from services.user_service import add_user
from services.warehouse_service import add_warehouse
from models.user_models import NewUser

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