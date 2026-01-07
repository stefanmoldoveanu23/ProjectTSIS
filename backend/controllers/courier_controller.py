from fastapi import APIRouter, HTTPException
from typing import List

from models.optimizer_models import Route
from models.courier_models import NewCourier, Courier, CourierUpdate
from models.user_models import UserType
from services import user_service, courier_service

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

@router.get("/{courier_id}/routes", response_model=Route)
def get_courier_route(courier_id: str):
    try:
        return courier_service.get_courier_route(courier_id)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))