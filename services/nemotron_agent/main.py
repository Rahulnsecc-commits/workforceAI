"""
Nemotron Agent Service - FastAPI wrapper for Nemotron capabilities
"""

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import logging
import sys

# Add parent directory to path for imports
sys.path.insert(0, '/app')

from agent.client import get_nemotron_client
from agent.schemas.rules_schema import Ruleset, Rule
from agent.schemas.explanation_schema import Explanation
from agent.schemas.relax_schema import RelaxationSuggestions

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Nemotron Agent Service",
    description="NVIDIA Nemotron integration for policy extraction, explanations, and intelligent relaxations",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response Models

class PolicyExtractRequest(BaseModel):
    policy_text: str
    policy_doc_id: str
    scope: Dict[str, Any]


class PolicyExtractResponse(BaseModel):
    ruleset: Dict
    status: str = "success"


class PreferenceParseRequest(BaseModel):
    preferences: List[Dict]
    emp_id: str


class PreferenceParseResponse(BaseModel):
    constraints: List[Dict]
    status: str = "success"


class ExplainScheduleRequest(BaseModel):
    shift: Dict
    employee: Dict
    demand: Dict
    constraint_hits: List[Dict]
    policy_citations: List[Dict] = []


class ExplainScheduleResponse(BaseModel):
    explanation: Dict
    status: str = "success"


class RelaxationRequest(BaseModel):
    infeasibility_report: Dict
    ruleset: Dict
    context: Dict


class RelaxationResponse(BaseModel):
    suggestions: List[Dict]
    status: str = "success"


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "nemotron-agent",
        "version": "1.0.0"
    }


# Policy extraction endpoint
@app.post("/extract-rules", response_model=PolicyExtractResponse)
async def extract_rules(request: PolicyExtractRequest):
    """
    Extract structured rules from policy document text.
    Uses Nemotron to parse PDF content into JSON ruleset.
    """
    try:
        logger.info(f"Extracting rules from policy: {request.policy_doc_id}")
        
        client = get_nemotron_client()
        
        # INSTANT DEMO MODE - Skip API call if no key
        if hasattr(client, 'demo_mode') and client.demo_mode:
            logger.warning("🎭 DEMO MODE: Returning instant demo rules (no API key configured)")
            demo_ruleset = {
                "rules": [
                    {
                        "rule_id": "demo_meal_break",
                        "constraint_type": "hard",
                        "category": "meal_breaks",
                        "description": "Employees working 6+ hours must receive 30-minute meal break between 2nd-5th hour of shift",
                        "scope": {"states": ["CA", "IL"]},
                        "citations": [{"policy_doc_id": request.policy_doc_id, "page": 1, "section": "512"}]
                    },
                    {
                        "rule_id": "demo_rest_shift",
                        "constraint_type": "hard",
                        "category": "rest_between_shifts",
                        "description": "Minimum 10 hours rest between end of one shift and start of next shift",
                        "scope": {"states": ["IL"]},
                        "citations": [{"policy_doc_id": request.policy_doc_id, "page": 2, "section": "4"}]
                    },
                    {
                        "rule_id": "demo_overtime",
                        "constraint_type": "hard",
                        "category": "overtime",
                        "description": "Overtime compensation at 1.5x regular rate for hours worked over 40 per week",
                        "scope": {"states": ["CA", "IL"]},
                        "citations": [{"policy_doc_id": request.policy_doc_id, "page": 3, "section": "510"}]
                    },
                    {
                        "rule_id": "demo_max_hours",
                        "constraint_type": "hard",
                        "category": "daily_limits",
                        "description": "Maximum 12 hours work per day except in declared emergencies",
                        "scope": {"states": ["IL"]},
                        "citations": [{"policy_doc_id": request.policy_doc_id, "page": 4, "section": "5"}]
                    },
                    {
                        "rule_id": "demo_pharmacy_coverage",
                        "constraint_type": "hard",
                        "category": "staffing_requirements",
                        "description": "Licensed pharmacist must be present during all pharmacy operating hours",
                        "scope": {"states": ["CA", "IL"]},
                        "citations": [{"policy_doc_id": request.policy_doc_id, "page": 5, "section": "Corporate Policy 2.1"}]
                    },
                    {
                        "rule_id": "demo_min_staff",
                        "constraint_type": "hard",
                        "category": "staffing_requirements",
                        "description": "Minimum 2 frontdesk staff during peak hours (10am-6pm)",
                        "scope": {"states": ["CA", "IL"]},
                        "citations": [{"policy_doc_id": request.policy_doc_id, "page": 5}]
                    },
                    {
                        "rule_id": "demo_closing_fairness",
                        "constraint_type": "soft",
                        "category": "fairness",
                        "description": "No employee scheduled more than 3 closing shifts per week to promote work-life balance",
                        "scope": {"states": ["CA", "IL"]},
                        "citations": [{"policy_doc_id": request.policy_doc_id, "page": 6}]
                    },
                    {
                        "rule_id": "demo_weekend_rotation",
                        "constraint_type": "soft",
                        "category": "fairness",
                        "description": "Weekend shifts distributed fairly - no more than 2 consecutive weekends for same employee",
                        "scope": {"states": ["CA", "IL"]},
                        "citations": [{"policy_doc_id": request.policy_doc_id, "page": 6}]
                    },
                    {
                        "rule_id": "demo_shift_preferences",
                        "constraint_type": "soft",
                        "category": "preferences",
                        "description": "Employee shift preferences should be honored when possible without violating hard constraints",
                        "scope": {"states": ["CA", "IL"]},
                        "citations": [{"policy_doc_id": request.policy_doc_id, "page": 7}]
                    },
                    {
                        "rule_id": "demo_seniority",
                        "constraint_type": "soft",
                        "category": "preferences",
                        "description": "Higher seniority employees get priority for preferred shift times when conflicts occur",
                        "scope": {"states": ["CA", "IL"]},
                        "citations": [{"policy_doc_id": request.policy_doc_id, "page": 7}]
                    }
                ],
                "metadata": {"source": "demo_mode", "policy_doc_id": request.policy_doc_id}
            }
            return PolicyExtractResponse(ruleset=demo_ruleset, status="demo")
        
        # Real API call
        ruleset = await client.extract_policy_rules(
            policy_text=request.policy_text,
            policy_doc_id=request.policy_doc_id,
            scope=request.scope
        )
        
        logger.info(f"Extracted {len(ruleset.get('rules', []))} rules")
        
        return PolicyExtractResponse(
            ruleset=ruleset,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Policy extraction failed: {e}")
        logger.warning("⚠️ Returning demo rules as fallback")
        # Return demo data instead of failing
        demo_ruleset = {
            "rules": [
                {
                    "rule_id": "demo_fallback_001",
                    "constraint_type": "hard",
                    "category": "meal_breaks",
                    "description": "30-minute meal break for 6+ hour shifts (demo data)",
                    "scope": {"states": ["CA", "IL"]},
                    "citations": [{"policy_doc_id": request.policy_doc_id, "page": 1}]
                },
                {
                    "rule_id": "demo_fallback_002",
                    "constraint_type": "soft",
                    "category": "preferences",
                    "description": "Distribute closing shifts fairly among staff (demo data)",
                    "scope": {"states": ["CA", "IL"]},
                    "citations": []
                }
            ],
            "metadata": {"source": "error_fallback"}
        }
        return PolicyExtractResponse(ruleset=demo_ruleset, status="fallback")


# Preference parsing endpoint
@app.post("/parse-preferences", response_model=PreferenceParseResponse)
async def parse_preferences(request: PreferenceParseRequest):
    """
    Convert natural language preferences to structured constraints.
    """
    try:
        logger.info(f"Parsing preferences for employee: {request.emp_id}")
        
        client = get_nemotron_client()
        constraints = await client.parse_preferences(
            preferences=request.preferences,
            emp_id=request.emp_id
        )
        
        logger.info(f"Parsed {len(constraints)} constraints")
        
        return PreferenceParseResponse(
            constraints=constraints,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Preference parsing failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Preference parsing failed: {str(e)}"
        )


# Explanation endpoint
@app.post("/explain", response_model=ExplainScheduleResponse)
async def explain_schedule(request: ExplainScheduleRequest):
    """
    Generate natural language explanation for a shift assignment.
    Includes reasons, tradeoffs, and policy citations.
    """
    try:
        shift_id = request.shift.get("shift_id", "unknown")
        logger.info(f"Explaining shift: {shift_id}")
        
        client = get_nemotron_client()
        explanation = await client.explain_schedule(
            shift=request.shift,
            employee=request.employee,
            demand=request.demand,
            constraint_hits=request.constraint_hits,
            policy_citations=request.policy_citations
        )
        
        logger.info(f"Generated explanation with {len(explanation.get('top_reasons', []))} reasons")
        
        return ExplainScheduleResponse(
            explanation=explanation,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Explanation generation failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Explanation failed: {str(e)}"
        )


# Relaxation suggestions endpoint
@app.post("/suggest-relaxations", response_model=RelaxationResponse)
async def suggest_relaxations(request: RelaxationRequest):
    """
    Suggest minimal rule relaxations when schedule is infeasible.
    Ranked by impact and feasibility.
    """
    try:
        logger.info("Generating relaxation suggestions for infeasible schedule")
        
        client = get_nemotron_client()
        suggestions = await client.suggest_relaxations(
            infeasibility_report=request.infeasibility_report,
            ruleset=request.ruleset,
            context=request.context
        )
        
        logger.info(f"Generated {len(suggestions)} relaxation suggestions")
        
        return RelaxationResponse(
            suggestions=suggestions,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Relaxation suggestion failed: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Relaxation suggestion failed: {str(e)}"
        )


# Test endpoint for development
@app.post("/test-completion")
async def test_completion(prompt: str):
    """
    Test endpoint for raw Nemotron completion.
    For development/debugging only.
    """
    try:
        client = get_nemotron_client()
        
        response = await client.complete(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=500
        )
        
        return {
            "response": response,
            "status": "success"
        }
        
    except Exception as e:
        logger.error(f"Test completion failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Test failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
