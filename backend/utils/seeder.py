import os
from services.user_service import add_user
from models.user_models import NewUser

def seed_user(user: NewUser):
    try:
        user_entry = user.into_entry()
        user_entry.email_code = None

        return add_user(user_entry)
    except Exception as e:
        print("Failed seeding user:", e)

def seed_admin():
    admin = NewUser(
        name="admin",
        email=os.environ.get("EMAIL_ADDRESS"),
        password=os.environ.get("ADMIN_PASSWORD"),
    )

    seed_user(admin)