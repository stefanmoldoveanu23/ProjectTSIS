import os
from services.user_service import add_user
from models.user_models import NewUser

def seed_admin():
    admin = NewUser(
        name="admin",
        email=os.environ.get("EMAIL_ADDRESS"),
        password=os.environ.get("ADMIN_PASSWORD"),
    )

    try:
        admin_entry = admin.into_entry()
        admin_entry.email_code = None

        add_user(admin_entry)
        print("Added admin account successfully")
    except Exception as e:
        print("Failed seeding admin account:", e)