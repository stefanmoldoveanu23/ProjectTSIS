from typing import Optional
from pydantic import Field
from enum import StrEnum

from models.base_model import BaseModel
from models.optimizer_models import Location

class PackageStatus(StrEnum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"

class PackageEntry(BaseModel):
    warehouse_id: str
    destination: Location
    weight: float
    status: PackageStatus

class NewPackage(BaseModel):
    warehouse_id: str
    destination: Location
    weight: float = Field(gt=0, description="Weight in kilograms")

    def into_entry(self) -> PackageEntry:
        return PackageEntry(
            warehouse_id=self.warehouse_id,
            destination=self.destination,
            weight=self.weight,
            status=PackageStatus.PENDING
        )

class PackageUpdate(BaseModel):
    status: Optional[PackageStatus] = None
    assigned_courier_id: Optional[str] = None

class Package(BaseModel):
    id: str
    warehouse_id: str
    destination: Location
    weight: float
    status: PackageStatus
    assigned_courier_id: Optional[str] = None
