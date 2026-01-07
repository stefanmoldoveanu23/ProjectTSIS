from dotenvy import load_env, read_file
load_env(read_file('.env'))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models.schemas import (
    RouteResponse, OptimizationResult, ComparisonResult
)
from controllers import (
    user_controller, courier_controller, manager_controller, warehouse_controller,
    package_controller
)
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
app.include_router(package_controller.router)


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
