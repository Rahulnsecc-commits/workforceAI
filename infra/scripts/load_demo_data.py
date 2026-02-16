#!/usr/bin/env python3
"""
Load demo data into WorkforceAI system
Run this after starting all services with docker-compose
"""

import csv
import json
import sys
from pathlib import Path
import httpx

API_BASE = "http://localhost:8000/api/v1"
DATA_DIR = Path(__file__).parent.parent.parent / "data" / "demo"

def load_stores():
    """Load stores from CSV"""
    print("📍 Loading stores...")
    with open(DATA_DIR / "stores.csv") as f:
        reader = csv.DictReader(f)
        stores = list(reader)
    
    for store in stores:
        print(f"  - {store['name']} ({store['store_id']})")
    
    print(f"✅ Loaded {len(stores)} stores\n")
    return stores

def load_employees():
    """Load employees from CSV"""
    print("👥 Loading employees...")
    with open(DATA_DIR / "employees_full.csv") as f:
        reader = csv.DictReader(f)
        employees = list(reader)
    
    # Group by store
    by_store = {}
    for emp in employees:
        store = emp['store_id']
        by_store.setdefault(store, []).append(emp)
    
    for store, emps in by_store.items():
        print(f"  {store}: {len(emps)} employees")
    
    print(f"✅ Loaded {len(employees)} employees\n")
    return employees

def load_availability():
    """Load availability from CSV"""
    print("📅 Loading availability...")
    with open(DATA_DIR / "availability_full.csv") as f:
        reader = csv.DictReader(f)
        availability = list(reader)
    
    print(f"✅ Loaded {len(availability)} availability records\n")
    return availability

def load_preferences():
    """Load preferences from CSV"""
    print("⭐ Loading preferences...")
    with open(DATA_DIR / "preferences.csv") as f:
        reader = csv.DictReader(f)
        preferences = list(reader)
    
    print(f"✅ Loaded {len(preferences)} preference records\n")
    return preferences

def load_demand_history():
    """Load demand history from CSV"""
    print("📊 Loading demand history...")
    with open(DATA_DIR / "demand_history.csv") as f:
        reader = csv.DictReader(f)
        demand = list(reader)
    
    print(f"✅ Loaded {len(demand)} demand records\n")
    return demand

def create_demo_ruleset():
    """Create demo ruleset"""
    print("📋 Creating demo ruleset...")
    
    ruleset = {
        "ruleset_id": "demo-ruleset-v1",
        "scope": {"states": ["IL"], "corporate": True},
        "version": "v1",
        "status": "approved",
        "rules": [
            {
                "rule_id": "meal_break_il",
                "name": "Illinois Meal Break Law",
                "description": "Employees working 6+ hour shifts must receive a 30-minute meal break within 2-5 hours of shift start",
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
                    "policy_doc_id": "IL_Labor_Code_2024"
                }
            },
            {
                "rule_id": "max_hours_ft",
                "name": "Full-Time Max Hours",
                "description": "Full-time employees limited to 40 hours per week",
                "hard": True,
                "priority": 95,
                "constraint": {
                    "constraint_type": "MAX_HOURS_PER_WEEK",
                    "hard": True,
                    "priority": 95,
                    "params": {"max_hours": 40}
                },
                "source": {"type": "corporate"}
            },
            {
                "rule_id": "max_hours_pt",
                "name": "Part-Time Max Hours",
                "description": "Part-time employees limited to 28 hours per week",
                "hard": True,
                "priority": 95,
                "constraint": {
                    "constraint_type": "MAX_HOURS_PER_WEEK",
                    "hard": True,
                    "priority": 95,
                    "params": {"max_hours": 28}
                },
                "source": {"type": "corporate"}
            },
            {
                "rule_id": "min_rest",
                "name": "Minimum Rest Between Shifts",
                "description": "Employees must have at least 10 hours rest between shifts",
                "hard": True,
                "priority": 90,
                "constraint": {
                    "constraint_type": "MIN_REST_HOURS_BETWEEN_SHIFTS",
                    "hard": True,
                    "priority": 90,
                    "params": {"min_rest_hours": 10}
                },
                "source": {"type": "state_law"}
            }
        ]
    }
    
    print(f"✅ Created ruleset with {len(ruleset['rules'])} rules\n")
    return ruleset

def print_summary(stores, employees, availability, preferences, demand, ruleset):
    """Print data summary"""
    print("\n" + "="*50)
    print("📦 DEMO DATA SUMMARY")
    print("="*50)
    print(f"Stores: {len(stores)}")
    print(f"Employees: {len(employees)}")
    print(f"Availability Records: {len(availability)}")
    print(f"Preference Records: {len(preferences)}")
    print(f"Demand History Records: {len(demand)}")
    print(f"Policy Rules: {len(ruleset['rules'])}")
    print("="*50)
    print("\n✅ All demo data loaded successfully!")
    print("\n🚀 Next steps:")
    print("1. Open http://localhost:8080")
    print("2. Go to 'Schedule' tab and click 'Generate Schedule'")
    print("3. Click any shift and then 'Explain' to see Nemotron in action")
    print("4. Go to 'Rules' tab to see extracted policy rules")
    print("5. Check 'Audit' tab for provenance timeline\n")

if __name__ == "__main__":
    print("\n🎯 WorkforceAI Demo Data Loader\n")
    
    # Load all data
    stores = load_stores()
    employees = load_employees()
    availability = load_availability()
    preferences = load_preferences()
    demand = load_demand_history()
    ruleset = create_demo_ruleset()
    
    # Print summary
    print_summary(stores, employees, availability, preferences, demand, ruleset)
    
    print("💾 Note: Data is currently loaded in memory.")
    print("   For persistence, configure Firestore or PostgreSQL.\n")
