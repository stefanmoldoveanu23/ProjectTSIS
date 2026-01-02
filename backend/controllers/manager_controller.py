from fastapi import APIRouter

from models.manager_models import NewManager
from services import user_service

router = APIRouter(prefix="/managers", tags=["managers"])

@router.post("")
def create(manager: NewManager):
    user_service.create_user(manager)