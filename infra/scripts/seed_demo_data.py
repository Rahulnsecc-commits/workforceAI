#!/usr/bin/env python3
"""
Seed demo data for WorkforceAI
"""

import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent.parent / "data" / "demo"

def seed_stores():
    """Load stores from CSV"""
    with open(DATA_DIR / "stores.csv") as f:
        reader = csv.DictReader(f)
        stores = list(reader)
    
    print(f"Loaded {len(stores)} stores")
    # TODO: POST to API
    
def seed_employees():
    """Load employees from CSV"""
    with open(DATA_DIR / "employees.csv") as f:
        reader = csv.DictReader(f)
        employees = list(reader)
    
    print(f"Loaded {len(employees)} employees")
    # TODO: POST to API

def seed_demo_ruleset():
    """Create demo ruleset"""
    ruleset = {
        "ruleset_id": "demo-ruleset-v1",
        "scope": {"states": ["IL"], "corporate": True},
        "version": "v1",
        "status": "approved",
        "rules": [
            {
                "rule_id": "meal_break_il",
                "name": "Illinois meal break",
                "description": "6+ hour shifts require 30min meal break",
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
                "source": {"type": "state_law"}
            }
        ]
    }
    
    print("Created demo ruleset")
    # TODO: POST to API

if __name__ == "__main__":
    print("Seeding demo data...")
    seed_stores()
    seed_employees()
    seed_demo_ruleset()
    print("Done!")
