import os

from google.cloud import firestore

from models.courier_models import CourierEntry, Courier
from models.manager_models import ManagerEntry, Manager
from utils.firestore import database
from utils import smtp
from models.user_models import *

def type_to_class(user_type: UserType):
    if user_type == UserType.ADMIN:
        return User
    elif user_type == UserType.COURIER:
        return Courier
    else:
        return Manager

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
        raise Exception("User already exists")

    document = database.collection("users").document()

    document.set(user.into_document())
    return document.id

def update_user(user_id: str, user: UserUpdate) -> User:
    document = database.collection("users").document(user_id)

    if not document.get().exists:
        raise Exception("Courier not found")

    document.update(user.into_document())
    user_type = UserType(int(document.get().get("user_type")))
    return type_to_class(user_type).from_document(document.get())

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

def get_users_of_type(user_type: UserType) -> list[User]:
    return list(map(lambda user: type_to_class(user_type).from_document(user),
                    database.collection("users").where("user_type", "==", user_type).get()))