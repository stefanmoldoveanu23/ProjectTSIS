from fastapi import APIRouter, Depends
from typing import Annotated

from models.courier_models import NewCourier, Courier
from services import user_service
from utils.jwt_utils import decode_user

router = APIRouter(prefix="/couriers", tags=["couriers"])

@router.post("")
def create(courier: NewCourier):
    user_service.create_user(courier)

@router.get("/authorized")
def authorized(courier: Annotated[Courier, Depends(decode_user(Courier))]):
    print(courier)