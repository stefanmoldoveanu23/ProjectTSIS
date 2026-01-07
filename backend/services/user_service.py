import os

from google.cloud import firestore

from models.courier_models import CourierEntry
from models.manager_models import ManagerEntry
from utils.firestore import database
from utils import smtp
from models.user_models import *
from fastapi import HTTPException

def create_user(user: NewUser):
    user_entry = user.into_entry()

    add_user(user_entry)
    
    # Try to send verification email, but don't fail if SMTP is not configured
    try:
        send_verification_email(user_entry)
    except Exception as e:
        print(f"⚠️  Could not send verification email: {e}")
        print(f"ℹ️  User created but email verification is disabled")

def add_user(user: UserEntry):
    if get_user_by_email(user.email) is not None:
        raise HTTPException(status_code=400, detail="Email already registered")

    document = database.collection("users").document()

    document.set(user.into_document())

def get_user_by_email(email: str) -> UserEntry | None :
    document = database.collection("users").where("email", "==", email).get()

    if len(document) == 0:
        return None

    user = UserEntry.from_document(document[0])
    if user.user_type == UserType.ADMIN:
        return user
    elif user.user_type == UserType.MANAGER:
        return ManagerEntry.from_document(document[0])
    elif user.user_type == UserType.COURIER:
        return CourierEntry.from_document(document[0])
    return None

def get_user_by_code(code: str) -> UserEntry | None :
    document = database.collection("users").where("email_code", "==", code).get()

    if len(document) == 0:
        return None

    return UserEntry.from_document(document[0])

def verify_email_code(user: UserEntry):
    document = database.collection("users").document(user.id)

    document.update({ "email_code": firestore.DELETE_FIELD })

def send_verification_email(user: UserEntry):
    if user.email_code is None:
        return

    link = f"http://{os.environ.get("HOST")}:{os.environ.get("PORT")}/users/verify/{user.email_code}"
    smtp.send_email(
        user.email,
        "E-mail verification for Project TSIS",
        body=f"Access the link {link} in order to verify your email address.",
        html=f"<html><head></head><body><p>Access this <a href=\"{link}\">link</a> in order to verify your email address.</p></body></html>"
    )