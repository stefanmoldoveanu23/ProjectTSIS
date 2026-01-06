from dotenvy import load_env, read_file
load_env(read_file('.env'))

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from datetime import datetime

from utils.firestore import database
from models.schemas import (
    PackageCreate, PackageUpdate, PackageResponse,
    RouteResponse, OptimizationResult, ComparisonResult,
    Location, PackageStatus
)
from controllers import user_controller, courier_controller, manager_controller, warehouse_controller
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
app.include_router(warehouse_controller.router)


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
