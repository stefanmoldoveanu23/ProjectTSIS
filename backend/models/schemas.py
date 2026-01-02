from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class Location(BaseModel):
    lat: float
    lng: float
    address: Optional[str] = None


class PackageStatus(str, Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"


class CourierStatus(str, Enum):
    AVAILABLE = "available"
    BUSY = "busy"


class VehicleType(str, Enum):
    MOTORCYCLE = "motorcycle"
    CAR = "car"
    VAN = "van"


class WaypointType(str, Enum):
    WAREHOUSE = "warehouse"
    DELIVERY = "delivery"


# Request/Response Models
class WarehouseCreate(BaseModel):
    name: str
    location: Location


class WarehouseResponse(BaseModel):
    id: str
    name: str
    location: Location
    created_at: Optional[datetime] = None


class PackageCreate(BaseModel):
    warehouse_id: str
    destination: Location
    weight: float = Field(gt=0, description="Weight in kg")


class PackageUpdate(BaseModel):
    status: Optional[PackageStatus] = None
    assigned_courier_id: Optional[str] = None


class PackageResponse(BaseModel):
    id: str
    warehouse_id: str
    destination: Location
    weight: float
    status: PackageStatus
    assigned_courier_id: Optional[str] = None
    created_at: Optional[datetime] = None


class CourierCreate(BaseModel):
    name: str
    vehicle_type: VehicleType
    max_capacity: float = Field(gt=0, description="Max capacity in kg")
    home_warehouse_id: str
    cross_warehouse_enabled: bool = False


class CourierUpdate(BaseModel):
    name: Optional[str] = None
    max_capacity: Optional[float] = None
    cross_warehouse_enabled: Optional[bool] = None
    status: Optional[CourierStatus] = None
    current_location: Optional[Location] = None


class CourierResponse(BaseModel):
    id: str
    name: str
    vehicle_type: VehicleType
    max_capacity: float
    current_location: Optional[Location] = None
    home_warehouse_id: str
    cross_warehouse_enabled: bool
    status: CourierStatus
    created_at: Optional[datetime] = None


class Waypoint(BaseModel):
    location: Location
    type: WaypointType
    package_id: Optional[str] = None
    warehouse_id: Optional[str] = None


class RouteResponse(BaseModel):
    id: str
    courier_id: str
    package_ids: List[str]
    waypoints: List[Waypoint]
    total_distance: float
    estimated_time: float
    created_at: Optional[datetime] = None


class OptimizationMetrics(BaseModel):
    total_distance: float
    packages_per_courier: dict[str, int]
    optimization_time: float
    num_couriers: int
    num_packages: int


class OptimizationResult(BaseModel):
    routes: List[RouteResponse]
    metrics: OptimizationMetrics
    assignment_summary: dict[str, List[str]]  # courier_id -> package_ids


class ComparisonResult(BaseModel):
    naive: OptimizationResult
    optimized: OptimizationResult

