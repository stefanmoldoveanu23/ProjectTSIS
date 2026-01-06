from utils.firestore import database
from typing import List

from models.warehouse_models import NewWarehouse, Warehouse


def add_warehouse(warehouse: NewWarehouse) -> Warehouse:
    document = database.collection("warehouses").document()

    document.set(warehouse.into_document())
    return Warehouse.from_document(database.collection("warehouses").document(document.id).get())

def get_warehouses() -> List[Warehouse]:
    return list(map(lambda warehouse: Warehouse.from_document(warehouse), database.collection("warehouses").get()))

def get_warehouse(warehouse_id: str) -> Warehouse | None:
    document = database.collection("warehouses").document(warehouse_id).get()

    return Warehouse.from_document(document) if document.exists else None