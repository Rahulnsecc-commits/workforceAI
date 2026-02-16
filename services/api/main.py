"""
API Gateway - Main entry point for WorkforceAI
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Any
import httpx
import os
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="WorkforceAI API Gateway",
    description="Main API for workforce scheduling system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs
OPTIMIZER_URL = os.getenv("OPTIMIZER_API_BASE", "http://optimizer:8001")
NEMOTRON_URL = os.getenv("NEMOTRON_API_BASE", "http://nemotron-agent:8004")
FORECAST_URL = os.getenv("FORECAST_API_BASE", "http://forecasting:8002")

class ScheduleGenerateRequest(BaseModel):
    store_id: str
    week_id: str
    ruleset_id: str
    objective_weights: Dict

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "api-gateway"}

@app.get("/api/v1/stores")
async def list_stores():
    """List available stores"""
    import csv
    from pathlib import Path
    
    csv_path = Path("/data/demo/stores.csv")
    stores = []
    
    try:
        if csv_path.exists():
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                stores = list(reader)
        else:
            raise FileNotFoundError()
    except Exception as e:
        logger.warning(f"Could not load stores: {e}")
        stores = [
            {"store_id": "store_il_001", "name": "PharmaCare Chicago", "state": "IL"},
            {"store_id": "store_ca_001", "name": "PharmaCare LA", "state": "CA"}
        ]
    
    return {"stores": stores}

@app.post("/api/v1/schedules/generate")
async def generate_schedule(request: ScheduleGenerateRequest):
    """Generate optimized schedule"""
    try:
        # Mock data for demo
        employees = [
            {"emp_id": "emp_01", "name": "Alex", "max_hours_week": 40},
            {"emp_id": "emp_02", "name": "Jordan", "max_hours_week": 40},
        ]
        
        demand = {i: {"frontdesk": 2, "rx": 1} for i in range(336)}  # 7*24*2
        
        ruleset = {"rules": []}
        
        store_hours = {"open": "08:00", "close": "22:00"}
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{OPTIMIZER_URL}/solve",
                json={
                    "employees": employees,
                    "demand": demand,
                    "ruleset": ruleset,
                    "store_hours": store_hours,
                    "week_id": request.week_id,
                    "objective_weights": request.objective_weights
                },
                timeout=60.0
            )
            result = response.json()
        
        return {
            "ok": True,
            "roster_id": "rost_demo_001",
            "status": result.get("status"),
            "metrics": result.get("metrics", {}),
            "roster": result.get("roster", {})
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/v1/schedules/generate")
async def generate_schedule(request: ScheduleGenerateRequest):
    """Generate optimized schedule"""
    try:
        # Mock data for demo
        employees = [
            {"emp_id": "emp_01", "name": "Alex", "max_hours_week": 40},
            {"emp_id": "emp_02", "name": "Jordan", "max_hours_week": 40},
        ]
        
        demand = {i: {"frontdesk": 2, "rx": 1} for i in range(336)}  # 7*24*2
        
        ruleset = {"rules": []}
        
        store_hours = {"open": "08:00", "close": "22:00"}
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{OPTIMIZER_URL}/solve",
                json={
                    "employees": employees,
                    "demand": demand,
                    "ruleset": ruleset,
                    "store_hours": store_hours,
                    "week_id": request.week_id,
                    "objective_weights": request.objective_weights
                },
                timeout=60.0
            )
            result = response.json()
        
        return {
            "ok": True,
            "roster_id": "rost_demo_001",
            "status": result.get("status"),
            "metrics": result.get("metrics", {}),
            "roster": result.get("roster", {})
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/v1/schedules/{roster_id}")
async def get_schedule(roster_id: str):
    """Get schedule by ID"""
    # Demo schedule
    demo_schedule = {
        "roster_id": roster_id,
        "store_id": "store_101",
        "week_id": "2026-W07",
        "status": "review",
        "shifts": [
            {
                "shift_id": "sh_001",
                "emp_id": "emp_01",
                "role": "rx",
                "start": "2026-02-16T09:00:00-06:00",
                "end": "2026-02-16T17:00:00-06:00",
                "break_plan": {
                    "meal_break_minutes": 30,
                    "meal_break_start": "2026-02-16T13:00:00-06:00"
                },
                "source": "ai"
            },
            {
                "shift_id": "sh_002",
                "emp_id": "emp_02",
                "role": "frontdesk",
                "start": "2026-02-16T10:00:00-06:00",
                "end": "2026-02-16T18:00:00-06:00",
                "break_plan": {
                    "meal_break_minutes": 30,
                    "meal_break_start": "2026-02-16T14:00:00-06:00"
                },
                "source": "ai"
            }
        ],
        "metrics": {
            "total_shifts": 2,
            "understaffing_hours": 0.0,
            "overtime_hours": 0.0,
            "fairness_score": 0.85
        }
    }
    
    return {"roster": demo_schedule}

@app.post("/api/v1/schedules/{roster_id}/lock")
async def lock_schedule(roster_id: str):
    """Lock schedule"""
    return {
        "ok": True,
        "roster_id": roster_id,
        "status": "locked",
        "message": "Schedule locked successfully"
    }

@app.get("/api/v1/employees")
async def get_employees(store_id: str = None, status: str = "active"):
    """Get employees"""
    import csv
    from pathlib import Path
    
    # Load from actual CSV file (mounted volume)
    csv_path = Path("/data/demo/employees_full.csv")
    demo_employees = []
    
    try:
        if csv_path.exists():
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                for row in reader:
                    demo_employees.append({
                        "emp_id": row['emp_id'],
                        "store_id": row['store_id'],
                        "name": row['name'],
                        "role_primary": row['role_primary'],
                        "skills": row['skills'].split(';') if ';' in row['skills'] else row['skills'].split(','),
                        "employment_type": row['employment_type'],
                        "min_hours_week": int(row['min_hours_week']),
                        "max_hours_week": int(row['max_hours_week']),
                        "max_hours_day": int(row['max_hours_day']),
                        "wage": float(row['wage']),
                        "seniority": int(row['seniority']),
                        "status": row['status']
                    })
            logger.info(f"✅ Loaded {len(demo_employees)} employees from CSV")
        else:
            raise FileNotFoundError("CSV not found")
    except Exception as e:
        logger.warning(f"Could not load employees from CSV: {e}, using demo data")
        # Fallback demo data
        demo_employees = [
            {
                "emp_id": "emp_001",
                "store_id": "store_il_001",
                "name": "Alex Chen",
                "role_primary": "rx",
                "skills": ["rx_certified", "customer_service"],
                "employment_type": "FT",
                "min_hours_week": 30,
                "max_hours_week": 40,
                "max_hours_day": 10,
                "wage": 32.50,
                "seniority": 5,
                "status": "active"
            },
            {
                "emp_id": "emp_002",
                "store_id": "store_il_001",
                "name": "Jordan Smith",
                "role_primary": "frontdesk",
                "skills": ["cashier", "customer_service", "shift_lead"],
                "employment_type": "FT",
                "min_hours_week": 32,
                "max_hours_week": 40,
                "max_hours_day": 8,
                "wage": 18.00,
                "seniority": 3,
                "status": "active"
            }
        ]
    
    # Filter by store if provided
    if store_id:
        demo_employees = [e for e in demo_employees if e["store_id"] == store_id]
    
    return {"employees": demo_employees}

@app.post("/api/v1/schedules/explain")
async def explain_shift(request: Dict):
    """Explain shift assignment using Nemotron"""
    shift_id = request.get("shift_id")
    
    # Return mock explanation if Nemotron fails
    mock_explanation = {
        "shift_id": shift_id,
        "top_reasons": [
            {
                "code": "COVERAGE_NEED",
                "text": "Pharmacy department required minimum certified staff during operating hours",
                "priority": 10
            },
            {
                "code": "SKILL_MATCH",
                "text": "Employee has required rx_certified skill for this role",
                "priority": 9
            },
            {
                "code": "AVAILABILITY_FIT",
                "text": "Employee marked available during this time window",
                "priority": 7
            }
        ],
        "tradeoffs": [
            {
                "text": "Assigning this shift increases total overtime by 0.5 hours",
                "impact": "Small cost increase"
            }
        ],
        "citations": [
            {
                "policy_doc_id": "IL_Pharmacy_Law_2024",
                "page": 8,
                "chunk_id": "c_008_01",
                "excerpt": "Licensed pharmacist must be present during all hours of operation"
            }
        ],
        "summary": "Employee assigned to meet mandatory coverage requirement with proper certification."
    }
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{NEMOTRON_URL}/explain",
                json={
                    "shift": {"shift_id": shift_id},
                    "employee": {"emp_id": "emp_01", "name": "Alex"},
                    "demand": {"required_rx": 1},
                    "constraint_hits": [],
                    "policy_citations": []
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                explanation = response.json()
                return {"ok": True, "explanation": explanation.get("explanation", mock_explanation)}
            else:
                # Return mock on error
                return {"ok": True, "explanation": mock_explanation}
        
    except Exception as e:
        # Return mock explanation on error
        logger.warning(f"Nemotron explain failed, returning mock: {e}")
        return {"ok": True, "explanation": mock_explanation}

@app.get("/api/v1/rulesets")
async def get_rulesets(status: str = None):
    """Get rulesets"""
    # Demo ruleset
    demo_ruleset = {
        "ruleset_id": "demo-ruleset-v1",
        "scope": {"states": ["IL"], "corporate": True},
        "version": "v1",
        "status": "approved",
        "rules": [
            {
                "rule_id": "meal_break_il",
                "name": "Illinois Meal Break Law",
                "description": "Employees working 6+ hour shifts must receive a 30-minute meal break",
                "hard": True,
                "priority": 100,
                "constraint": {
                    "constraint_type": "MEAL_BREAK",
                    "hard": True,
                    "priority": 100,
                    "params": {
                        "min_shift_minutes": 360,
                        "meal_break_minutes": 30,
                        "break_window_start_minute": 120,
                        "break_window_end_minute": 300
                    }
                },
                "source": {
                    "type": "state_law",
                    "policy_doc_id": "IL_Labor_Code_2024",
                    "citations": [{
                        "policy_doc_id": "IL_Labor_Code_2024",
                        "page": 4,
                        "chunk_id": "c_004_02"
                    }]
                }
            }
        ]
    }
    
    return {"rulesets": [demo_ruleset]}

@app.get("/api/v1/audit")
async def get_audit_events(store_id: str = None, week_id: str = None):
    """Get audit events"""
    # Demo audit events
    demo_events = [
        {
            "event_id": "evt_001",
            "timestamp": "2026-02-14T09:00:00-06:00",
            "actor_type": "ai",
            "action": "generate",
            "details": "AI generated baseline schedule",
            "result": {"compliance_ok": True, "shifts_created": 45}
        },
        {
            "event_id": "evt_002",
            "timestamp": "2026-02-14T09:15:23-06:00",
            "actor_type": "manager",
            "actor_id": "manager_jane",
            "action": "edit_shift",
            "details": "Manager edited shift for emp_01",
            "result": {
                "compliance_ok": False,
                "violations": ["MEAL_BREAK_WINDOW_VIOLATION"]
            }
        }
    ]
    
    return {"events": demo_events}

@app.post("/api/v1/forecast/predict")
async def predict_forecast(request: Dict):
    """Forward to forecasting service"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{FORECAST_URL}/predict",
                json=request,
                timeout=30.0
            )
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
