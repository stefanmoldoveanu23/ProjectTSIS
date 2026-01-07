from fastapi import APIRouter, HTTPException
from typing import List

from models.manager_models import NewManager, Manager, ManagerUpdate
from models.user_models import UserType
from services import user_service

router = APIRouter(prefix="/managers", tags=["managers"])

@router.post("")
def create_manager(manager: NewManager):
    try:
        user_service.create_user(manager)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=List[Manager])
def get_managers():
    return user_service.get_users_of_type(UserType.MANAGER)

@router.patch("/{manager_id}", response_model=Manager)
def update_manager(manager_id: str, manager: ManagerUpdate):
    return user_service.update_user(manager_id, manager)