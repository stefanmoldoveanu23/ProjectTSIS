from fastapi import APIRouter, HTTPException

from models.optimizer_models import OptimizationResult, ComparisonResult
from optimizer.engine import optimize_routes, compare_algorithms

router = APIRouter(prefix="/optimizer", tags=["optimizer"])

@router.post("", response_model=OptimizationResult)
def perform_optimization():
    try:
        result = optimize_routes(mode="optimized")
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")

@router.post("/comparison", response_model=ComparisonResult)
def compare_optimization():
    try:
        result = compare_algorithms()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Comparison failed: {str(e)}")