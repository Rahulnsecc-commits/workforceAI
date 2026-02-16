"""
Schemas for explanations and relaxation suggestions
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class ExplanationReason(BaseModel):
    """Single reason why a shift was assigned"""
    code: str = Field(description="Machine-readable code: COVERAGE_NEED, SKILL_MATCH, etc.")
    text: str = Field(description="Human-readable explanation")
    priority: int = Field(ge=1, le=10, description="Importance 1-10")


class Tradeoff(BaseModel):
    """Tradeoff made in scheduling decision"""
    text: str
    impact: Optional[str] = None  # "increases overtime by 2h", etc.


class PolicyCitation(BaseModel):
    """Citation to policy document"""
    policy_doc_id: str
    page: int
    chunk_id: Optional[str] = None
    excerpt: Optional[str] = None


class Explanation(BaseModel):
    """Complete explanation for a shift assignment"""
    shift_id: str
    top_reasons: List[ExplanationReason] = Field(max_length=3)
    tradeoffs: Optional[List[Tradeoff]] = None
    citations: Optional[List[PolicyCitation]] = None
    summary: str = Field(description="1-2 sentence summary")


class RelaxationOption(BaseModel):
    """Single relaxation suggestion"""
    type: str = Field(description="Type of relaxation: RELAX_SOFT_RULE, EXTEND_HOURS, etc.")
    rule_id: Optional[str] = None
    description: str
    impact: str = Field(description="Expected impact on schedule feasibility")
    cost_estimate: Optional[float] = None  # Dollar cost if applicable
    affected_employees: Optional[List[str]] = None
    priority: int = Field(ge=1, le=10, description="Recommendation strength")


class RelaxationSuggestions(BaseModel):
    """Ranked list of relaxation options"""
    scenario: str = Field(description="Brief description of infeasibility")
    suggestions: List[RelaxationOption] = Field(max_length=5)
    recommended: Optional[str] = Field(default=None, description="ID of recommended option")


# Helper to create standard explanation reasons

STANDARD_REASON_CODES = {
    "COVERAGE_NEED": "Required to meet minimum staffing levels",
    "SKILL_MATCH": "Employee has required skill certification",
    "AVAILABILITY_FIT": "Employee is available during this time window",
    "PREFERENCE_MATCH": "Aligns with employee's stated preferences",
    "MINIMIZE_OVERTIME": "Chosen to reduce total overtime costs",
    "FAIRNESS": "Balances workload distribution across team",
    "CONTINUITY": "Maintains stability from previous week's schedule",
    "MANAGER_REQUEST": "Manager explicitly requested this assignment",
}


def create_standard_reason(code: str, priority: int = 5, context: str = "") -> ExplanationReason:
    """Create a standard explanation reason"""
    base_text = STANDARD_REASON_CODES.get(code, "Unknown reason")
    text = f"{base_text}. {context}".strip() if context else base_text
    
    return ExplanationReason(
        code=code,
        text=text,
        priority=priority
    )


# Helper for common relaxation types

def create_relax_soft_rule(rule_id: str, impact: str, priority: int = 7) -> RelaxationOption:
    """Create relaxation for lowering soft rule priority"""
    return RelaxationOption(
        type="RELAX_SOFT_RULE",
        rule_id=rule_id,
        description=f"Lower priority of soft rule '{rule_id}' temporarily",
        impact=impact,
        priority=priority
    )


def create_extend_hours_relaxation(
    emp_id: str,
    current_max: int,
    proposed_max: int,
    impact: str
) -> RelaxationOption:
    """Create relaxation for extending employee max hours"""
    return RelaxationOption(
        type="EXTEND_HOURS",
        description=f"Allow employee {emp_id} to work {proposed_max}h (up from {current_max}h)",
        impact=impact,
        affected_employees=[emp_id],
        priority=8
    )


def create_hire_temp_relaxation(
    role: str,
    hours_needed: float,
    cost: float
) -> RelaxationOption:
    """Create relaxation for hiring temporary worker"""
    return RelaxationOption(
        type="HIRE_TEMP",
        description=f"Hire temporary {role} worker for {hours_needed}h",
        impact=f"Covers {hours_needed}h of understaffing",
        cost_estimate=cost,
        priority=6
    )
