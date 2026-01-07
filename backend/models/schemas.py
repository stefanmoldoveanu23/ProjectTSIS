from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum


class Location(BaseModel):
    lat: float
    lng: float
    address: Optional[str] = None


class WaypointType(str, Enum):
    WAREHOUSE = "warehouse"
    DELIVERY = "delivery"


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

