from dotenvy import load_env, read_file
load_env(read_file('.env'))

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from datetime import datetime

from utils.firestore import database
from models.schemas import (
    WarehouseCreate, WarehouseResponse,
    PackageCreate, PackageUpdate, PackageResponse,
    CourierCreate, CourierUpdate, CourierResponse,
    RouteResponse, OptimizationResult, ComparisonResult,
    Location, PackageStatus, CourierStatus
)
from controllers import user_controller, courier_controller, manager_controller
from optimizer.engine import optimize_routes, compare_algorithms, get_courier_route

from utils import seeder

app = FastAPI(title="Multi-Depot Delivery Optimization Platform")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_controller.router)
app.include_router(courier_controller.router)
app.include_router(manager_controller.router)

# ==================== Warehouse Endpoints ====================

@app.post("/api/warehouses", response_model=WarehouseResponse)
def create_warehouse(warehouse: WarehouseCreate):
    """Create a new warehouse."""
    warehouse_data = {
        "name": warehouse.name,
        "location": warehouse.location.model_dump(),
        "created_at": datetime.now()
    }
    
    doc_ref = database.collection("warehouses").document()
    doc_ref.set(warehouse_data)
    
    return WarehouseResponse(
        id=doc_ref.id,
        name=warehouse.name,
        location=warehouse.location,
        created_at=warehouse_data["created_at"]
    )


@app.get("/api/warehouses", response_model=List[WarehouseResponse])
def list_warehouses():
    """List all warehouses."""
    warehouses = []
    docs = database.collection("warehouses").stream()
    
    for doc in docs:
        data = doc.to_dict()
        warehouses.append(WarehouseResponse(
            id=doc.id,
            name=data.get("name"),
            location=Location(**data.get("location")),
            created_at=data.get("created_at")
        ))
    
    return warehouses


@app.get("/api/warehouses/{warehouse_id}", response_model=WarehouseResponse)
def get_warehouse(warehouse_id: str):
    """Get warehouse details."""
    doc = database.collection("warehouses").document(warehouse_id).get()
    
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Warehouse not found")
    
    data = doc.to_dict()
    return WarehouseResponse(
        id=doc.id,
        name=data.get("name"),
        location=Location(**data.get("location")),
        created_at=data.get("created_at")
    )


# ==================== Package Endpoints ====================

@app.post("/api/packages", response_model=PackageResponse)
def create_package(package: PackageCreate):
    """Create a new package."""
    package_data = {
        "warehouse_id": package.warehouse_id,
        "destination": package.destination.model_dump(),
        "weight": package.weight,
        "status": PackageStatus.PENDING.value,
        "assigned_courier_id": None,
        "created_at": datetime.now()
    }
    
    doc_ref = database.collection("packages").document()
    doc_ref.set(package_data)
    
    return PackageResponse(
        id=doc_ref.id,
        warehouse_id=package.warehouse_id,
        destination=package.destination,
        weight=package.weight,
        status=PackageStatus.PENDING,
        assigned_courier_id=None,
        created_at=package_data["created_at"]
    )


@app.get("/api/packages", response_model=List[PackageResponse])
def list_packages(
    status: Optional[str] = Query(None),
    warehouse_id: Optional[str] = Query(None)
):
    """List packages with optional filters."""
    query = database.collection("packages")
    
    if status:
        query = query.where("status", "==", status)
    if warehouse_id:
        query = query.where("warehouse_id", "==", warehouse_id)
    
    packages = []
    docs = query.stream()
    
    for doc in docs:
        data = doc.to_dict()
        packages.append(PackageResponse(
            id=doc.id,
            warehouse_id=data.get("warehouse_id"),
            destination=Location(**data.get("destination")),
            weight=data.get("weight"),
            status=PackageStatus(data.get("status")),
            assigned_courier_id=data.get("assigned_courier_id"),
            created_at=data.get("created_at")
        ))
    
    return packages


@app.patch("/api/packages/{package_id}", response_model=PackageResponse)
def update_package(package_id: str, update: PackageUpdate):
    """Update package status."""
    doc_ref = database.collection("packages").document(package_id)
    doc = doc_ref.get()
    
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Package not found")
    
    update_data = {}
    if update.status:
        update_data["status"] = update.status.value
    if update.assigned_courier_id:
        update_data["assigned_courier_id"] = update.assigned_courier_id
    
    doc_ref.update(update_data)
    
    # Return updated package
    updated_doc = doc_ref.get()
    data = updated_doc.to_dict()
    
    return PackageResponse(
        id=updated_doc.id,
        warehouse_id=data.get("warehouse_id"),
        destination=Location(**data.get("destination")),
        weight=data.get("weight"),
        status=PackageStatus(data.get("status")),
        assigned_courier_id=data.get("assigned_courier_id"),
        created_at=data.get("created_at")
    )


@app.delete("/api/packages/{package_id}")
def delete_package(package_id: str):
    """Delete a package."""
    doc_ref = database.collection("packages").document(package_id)
    doc = doc_ref.get()
    
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Package not found")
    
    doc_ref.delete()
    return {"message": "Package deleted successfully"}


# ==================== Courier Endpoints ====================

@app.post("/api/couriers", response_model=CourierResponse)
def create_courier(courier: CourierCreate):
    """Create a new courier."""
    courier_data = {
        "name": courier.name,
        "max_capacity": courier.max_capacity,
        "current_location": None,
        "home_warehouse_id": courier.home_warehouse_id,
        "cross_warehouse_enabled": courier.cross_warehouse_enabled,
        "status": CourierStatus.AVAILABLE.value,
        "created_at": datetime.now()
    }
    
    doc_ref = database.collection("couriers").document()
    doc_ref.set(courier_data)
    
    return CourierResponse(
        id=doc_ref.id,
        name=courier.name,
        vehicle_type=courier.vehicle_type,
        max_capacity=courier.max_capacity,
        current_location=None,
        home_warehouse_id=courier.home_warehouse_id,
        cross_warehouse_enabled=courier.cross_warehouse_enabled,
        status=CourierStatus.AVAILABLE,
        created_at=courier_data["created_at"]
    )


@app.get("/api/couriers", response_model=List[CourierResponse])
def list_couriers():
    """List all couriers."""
    couriers = []
    docs = database.collection("couriers").stream()
    
    for doc in docs:
        data = doc.to_dict()
        current_loc = data.get("current_location")
        
        couriers.append(CourierResponse(
            id=doc.id,
            name=data.get("name"),
            vehicle_type=data.get("vehicle_type", "car"),  # Default to car for backwards compatibility
            max_capacity=data.get("max_capacity"),
            current_location=Location(**current_loc) if current_loc else None,
            home_warehouse_id=data.get("home_warehouse_id"),
            cross_warehouse_enabled=data.get("cross_warehouse_enabled", False),
            status=CourierStatus(data.get("status")),
            created_at=data.get("created_at")
        ))
    
    return couriers


@app.patch("/api/couriers/{courier_id}", response_model=CourierResponse)
def update_courier(courier_id: str, update: CourierUpdate):
    """Update courier details."""
    doc_ref = database.collection("couriers").document(courier_id)
    doc = doc_ref.get()
    
    if not doc.exists:
        raise HTTPException(status_code=404, detail="Courier not found")
    
    update_data = {}
    if update.name:
        update_data["name"] = update.name
    if update.max_capacity:
        update_data["max_capacity"] = update.max_capacity
    if update.cross_warehouse_enabled is not None:
        update_data["cross_warehouse_enabled"] = update.cross_warehouse_enabled
    if update.status:
        update_data["status"] = update.status.value
    if update.current_location:
        update_data["current_location"] = update.current_location.model_dump()
    
    doc_ref.update(update_data)
    
    # Return updated courier
    updated_doc = doc_ref.get()
    data = updated_doc.to_dict()
    current_loc = data.get("current_location")
    
    return CourierResponse(
        id=updated_doc.id,
        name=data.get("name"),
        vehicle_type=data.get("vehicle_type", "car"),
        max_capacity=data.get("max_capacity"),
        current_location=Location(**current_loc) if current_loc else None,
        home_warehouse_id=data.get("home_warehouse_id"),
        cross_warehouse_enabled=data.get("cross_warehouse_enabled", False),
        status=CourierStatus(data.get("status")),
        created_at=data.get("created_at")
    )


# ==================== Optimization Endpoints ====================

@app.post("/api/optimize", response_model=OptimizationResult)
def trigger_optimization():
    """Trigger route optimization."""
    try:
        result = optimize_routes(mode="optimized")
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")


@app.post("/api/optimize/compare", response_model=ComparisonResult)
def compare_optimization():
    """Compare naive vs optimized algorithms."""
    try:
        result = compare_algorithms()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")


@app.get("/api/routes/{courier_id}", response_model=RouteResponse)
def get_route(courier_id: str):
    """Get courier's current route."""
    route = get_courier_route(courier_id)
    
    if not route:
        raise HTTPException(status_code=404, detail="No route found for this courier")
    
    return route


@app.get("/")
def root():
    """Health check endpoint."""
    return {"message": "Multi-Depot Delivery Optimization Platform API", "status": "running"}

seeder.seed_admin()
