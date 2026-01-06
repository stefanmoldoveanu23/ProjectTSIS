from fastapi import APIRouter, HTTPException
from typing import List

from models.warehouse_models import Warehouse, NewWarehouse
from services import warehouse_service

router = APIRouter(prefix="/warehouses", tags=["warehouses"])

@router.post("", response_model=Warehouse)
def create_warehouse(warehouse: NewWarehouse):
    return warehouse_service.add_warehouse(warehouse)

@router.get("/{warehouse_id}", response_model=Warehouse)
def get_warehouse(warehouse_id: str):
    warehouse = warehouse_service.get_warehouse(warehouse_id)
    if warehouse is None:
        raise HTTPException(status_code=404, detail="Warehouse not found")
    return warehouse

@router.get("", response_model=List[Warehouse])
def get_warehouses():
    return warehouse_service.get_warehouses()