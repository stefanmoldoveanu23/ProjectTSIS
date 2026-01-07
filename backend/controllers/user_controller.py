from fastapi import APIRouter, HTTPException, Depends

from models.courier_models import NewCourier, Courier
from models.manager_models import NewManager, Manager
from models.user_models import *
from services import user_service
import bcrypt
from typing import List, Annotated

from utils.firestore import database
from utils.jwt_utils import decode_user, encode_user

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/register/manager")
def register_manager(manager: NewManager):
    user_service.create_user(manager)

@router.post("/register/courier")
def register_courier(courier: NewCourier):
    user_service.create_user(courier)

@router.get("", response_model=List[User])
def get_users():
    return list(map(lambda document: User.from_document(document), database.collection("users").get()))

@router.post("/login")
def login_user(user: LogInUser):
    user_entry = user_service.get_user_by_email(str(user.email))

    if not user_entry or not bcrypt.checkpw(user.password.encode(), user_entry.password.encode()):
        raise HTTPException(status_code=401, detail="Wrong email or password")
    elif user_entry.email_code is not None:
        raise HTTPException(status_code=401, detail="Email not validated yet")
    else:
        return encode_user(user_entry.model_dump())

@router.patch("/verify/{code}")
def verify_email(code: str):
    user_entry = user_service.get_user_by_code(code)

    if not user_entry:
        raise HTTPException(status_code=404, detail="User not found")
    elif user_entry.email_code is None:
        raise HTTPException(status_code=400, detail="Email address already verified")

    user_service.verify_email_code(user_entry)

@router.get("/authorized")
def authorized(user: Annotated[User, Depends(decode_user([User, Courier, Manager]))]):
    return user

@router.get("/courier_auth")
def courier_auth(courier: Annotated[Courier, Depends(decode_user(Courier))]):
    return courier
