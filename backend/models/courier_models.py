from typing import Optional
from enum import StrEnum

from pydantic import Field

from models import user_models
from models.base_model import BaseModel

from models.user_models import UserType


class Location(BaseModel):
    lat: float
    lng: float
    address: Optional[str] = None

class VehicleType(StrEnum):
    MOTORCYCLE = "motorcycle"
    CAR = "car"
    VAN = "van"

class CourierStatus(StrEnum):
    AVAILABLE = "available"
    BUSY = "busy"

class CourierEntry(user_models.UserEntry):
    vehicle_type: VehicleType
    max_capacity: float
    current_location: Optional[Location] = None
    home_warehouse_id: str
    cross_warehouse_enabled: bool
    status: CourierStatus

class NewCourier(user_models.NewUser):
    vehicle_type: VehicleType
    max_capacity: float = Field(gt=0, description="Max capacity in kg")
    home_warehouse_id: str
    cross_warehouse_enabled: bool

    def into_entry(self) -> CourierEntry:
        user_entry = super().into_entry()

        return CourierEntry(
            name=self.name,
            email=str(self.email),
            password=user_entry.password,
            user_type=UserType.COURIER,
            email_code=user_entry.email_code,
            vehicle_type=self.vehicle_type,
            home_warehouse_id=self.home_warehouse_id,
            cross_warehouse_enabled=self.cross_warehouse_enabled,
            status=CourierStatus.AVAILABLE,
            max_capacity=self.max_capacity,
        )

class CourierUpdate(user_models.UserUpdate):
    max_capacity: Optional[float] = None
    cross_warehouse_enabled: Optional[bool] = None
    status: Optional[CourierStatus] = None
    current_location: Optional[Location] = None

class Courier(user_models.User):
    vehicle_type: VehicleType
    max_capacity: float
    current_location: Optional[Location] = None
    home_warehouse_id: str
    cross_warehouse_enabled: bool
    status: CourierStatus

    @staticmethod
    def class_user_type() -> UserType:
        return UserType.COURIER