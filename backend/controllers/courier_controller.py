from fastapi import APIRouter, Depends, HTTPException
from typing import Annotated, List

from models.courier_models import NewCourier, Courier, CourierUpdate
from models.user_models import UserType
from services import user_service
from utils.jwt_utils import decode_user

router = APIRouter(prefix="/couriers", tags=["couriers"])

@router.post("")
def create_courier(courier: NewCourier):
    try:
        user_service.create_user(courier)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=List[Courier])
def get_couriers():
    return user_service.get_users_of_type(UserType.COURIER)

@router.patch("/{courier_id}", response_model=Courier)
def update_courier(courier_id: str, courier: CourierUpdate):
    return user_service.update_user(courier_id, courier)

@router.get("/authorized")
def authorized(courier: Annotated[Courier, Depends(decode_user(Courier))]):
    print(courier)