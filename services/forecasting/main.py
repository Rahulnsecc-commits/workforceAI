"""
Forecasting Service - Demand prediction
"""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Dict, List
import numpy as np
from datetime import datetime, timedelta

app = FastAPI(title="Forecasting Service", version="1.0.0")

class ForecastRequest(BaseModel):
    store_id: str
    week_id: str
    interval_minutes: int = 30

class ForecastResponse(BaseModel):
    forecast: List[Dict]
    status: str = "success"

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/predict", response_model=ForecastResponse)
async def predict_demand(request: ForecastRequest):
    """Generate demand forecast"""
    # Simplified: generate synthetic demand pattern
    forecast = []
    
    for day in range(7):
        for hour in range(24):
            # Simple pattern: higher during business hours
            base_demand = 1.0
            if 9 <= hour <= 20:
                base_demand = 2.5
            if 12 <= hour <= 14:  # Lunch rush
                base_demand = 3.0
            
            forecast.append({
                "day": day,
                "hour": hour,
                "required_frontdesk": int(base_demand * 2),
                "required_rx": int(base_demand),
                "confidence": 0.85
            })
    
    return ForecastResponse(forecast=forecast)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
