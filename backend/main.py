from dotenvy import load_env, read_file
load_env(read_file('.env'))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from controllers import (
    user_controller, courier_controller, manager_controller, warehouse_controller,
    package_controller, optimizer_controller
)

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
app.include_router(optimizer_controller.router)


@app.get("/")
def root():
    """Health check endpoint."""
    return {"message": "Multi-Depot Delivery Optimization Platform API", "status": "running"}
