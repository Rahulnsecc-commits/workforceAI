"""
Optimizer Service - OR-Tools CP-SAT wrapper
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any
import logging
import sys

sys.path.insert(0, '/app')

from optimizer.solve import ShiftOptimizer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Optimizer Service",
    description="OR-Tools CP-SAT scheduling optimizer",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class OptimizeRequest(BaseModel):
    employees: List[Dict]
    demand: Dict
    ruleset: Dict
    store_hours: Dict
    week_id: str
    objective_weights: Dict


class OptimizeResponse(BaseModel):
    status: str
    roster: Dict = None
    metrics: Dict = None
    infeasibility_report: Dict = None


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "optimizer"}


@app.post("/solve", response_model=OptimizeResponse)
async def solve_schedule(request: OptimizeRequest):
    """
    Solve scheduling optimization problem using OR-Tools CP-SAT.
    Returns roster or infeasibility report.
    """
    try:
        logger.info(f"Solving schedule for week {request.week_id}")
        logger.info(f"Employees: {len(request.employees)}")
        
        optimizer = ShiftOptimizer()
        result = optimizer.solve_schedule(
            employees=request.employees,
            demand=request.demand,
            ruleset=request.ruleset,
            store_hours=request.store_hours,
            week_id=request.week_id,
            objective_weights=request.objective_weights
        )
        
        if result["status"] == "feasible":
            return OptimizeResponse(
                status="feasible",
                roster=result["roster"],
                metrics=result["metrics"]
            )
        else:
            return OptimizeResponse(
                status="infeasible",
                infeasibility_report=result.get("reason", {})
            )
            
    except Exception as e:
        logger.error(f"Optimization failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
