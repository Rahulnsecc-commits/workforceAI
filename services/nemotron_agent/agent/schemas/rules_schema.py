"""
Pydantic schemas for rules and constraints.
All Nemotron outputs must validate against these schemas.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime


# Enums
Role = Literal["frontdesk", "rx"]
EmploymentType = Literal["FT", "PT"]

ConstraintType = Literal[
    # Coverage
    "COVERAGE_MIN",
    # Hours & rest
    "MAX_HOURS_PER_DAY",
    "MAX_HOURS_PER_WEEK",
    "MIN_REST_HOURS_BETWEEN_SHIFTS",
    "NO_OVERLAP_SHIFTS",
    # Breaks
    "MEAL_BREAK",
    "REST_BREAK",
    # Skills/roles
    "REQUIRES_SKILL",
    "ROLE_ONLY",
    # Preferences/fairness
    "AVOID_SHIFT_TYPE",
    "PREFER_SHIFT_WINDOW",
    "PREFER_DAYS_OFF",
    "FAIR_DISTRIBUTION",
    "STABILITY",
    # Manager controls
    "MANAGER_FIXED_ASSIGNMENT",
    "MANAGER_BLOCK_ASSIGNMENT"
]


class AppliesTo(BaseModel):
    """Scope where a constraint applies"""
    roles: Optional[List[Role]] = None
    employment_types: Optional[List[EmploymentType]] = None
    stores: Optional[List[str]] = None
    districts: Optional[List[str]] = None
    states: Optional[List[str]] = None


class Constraint(BaseModel):
    """A single constraint with typed parameters"""
    constraint_type: ConstraintType
    applies_to: Optional[AppliesTo] = None
    hard: bool
    priority: int = Field(ge=1, le=100, description="1-100, higher = more important")
    params: Dict[str, Any] = Field(description="Type-specific parameters")


class Citation(BaseModel):
    """Reference to a policy document location"""
    policy_doc_id: str
    page: int
    chunk_id: str
    excerpt: Optional[str] = None


class RuleSource(BaseModel):
    """Provenance of a rule"""
    type: Literal["state_law", "corporate", "manager", "llm_extracted"]
    policy_doc_id: Optional[str] = None
    citations: Optional[List[Citation]] = None


class Rule(BaseModel):
    """A single scheduling rule"""
    rule_id: str
    name: str
    description: str
    hard: bool
    priority: int = Field(ge=1, le=100)
    constraint: Constraint
    source: RuleSource


class RuleScope(BaseModel):
    """Where a ruleset applies"""
    corporate: Optional[bool] = None
    states: Optional[List[str]] = None
    districts: Optional[List[str]] = None
    stores: Optional[List[str]] = None


class Ruleset(BaseModel):
    """Versioned collection of rules"""
    ruleset_id: str
    scope: RuleScope
    version: str
    status: Literal["draft", "approved", "deprecated"]
    rules: List[Rule]
    created_at: Optional[datetime] = None
    approved_at: Optional[datetime] = None


# Example constraint schemas for validation

class CoverageMinParams(BaseModel):
    """Parameters for COVERAGE_MIN constraint"""
    interval_minutes: int = Field(default=30)
    series: List[Dict[str, Any]]  # {timestamp, min_staff}


class MaxHoursWeekParams(BaseModel):
    """Parameters for MAX_HOURS_PER_WEEK"""
    max_hours: int


class MealBreakParams(BaseModel):
    """Parameters for MEAL_BREAK constraint"""
    min_shift_minutes: int
    meal_break_minutes: int
    break_window_start_minute: int
    break_window_end_minute: int


class RequiresSkillParams(BaseModel):
    """Parameters for REQUIRES_SKILL"""
    skill: str


class AvoidShiftTypeParams(BaseModel):
    """Parameters for AVOID_SHIFT_TYPE"""
    shift_type: Literal["opening", "closing", "split", "overnight"]


class PreferShiftWindowParams(BaseModel):
    """Parameters for PREFER_SHIFT_WINDOW"""
    day: Literal["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    start: str  # HH:MM
    end: str    # HH:MM


class FairDistributionParams(BaseModel):
    """Parameters for FAIR_DISTRIBUTION"""
    target: Literal["closing_shifts", "weekend_shifts", "total_hours"]
    group_by: Literal["employee", "role"]
    method: Literal["min_variance", "balanced"]


def validate_constraint_params(constraint: Constraint) -> bool:
    """Validate constraint params match expected schema for type"""
    
    param_schemas = {
        "COVERAGE_MIN": CoverageMinParams,
        "MAX_HOURS_PER_WEEK": MaxHoursWeekParams,
        "MEAL_BREAK": MealBreakParams,
        "REQUIRES_SKILL": RequiresSkillParams,
        "AVOID_SHIFT_TYPE": AvoidShiftTypeParams,
        "PREFER_SHIFT_WINDOW": PreferShiftWindowParams,
        "FAIR_DISTRIBUTION": FairDistributionParams,
    }
    
    schema_cls = param_schemas.get(constraint.constraint_type)
    if schema_cls:
        try:
            schema_cls(**constraint.params)
            return True
        except Exception:
            return False
    
    return True  # Unknown types pass for now


# Helper functions for common constraints

def create_meal_break_rule(
    state: str = "IL",
    min_shift_hours: int = 6
) -> Rule:
    """Create standard meal break rule"""
    return Rule(
        rule_id=f"meal_break_{state.lower()}",
        name=f"Meal break compliance ({state})",
        description=f"Shifts >={min_shift_hours}h require 30m meal break between 2-5h into shift",
        hard=True,
        priority=100,
        constraint=Constraint(
            constraint_type="MEAL_BREAK",
            applies_to=AppliesTo(states=[state]),
            hard=True,
            priority=100,
            params={
                "min_shift_minutes": min_shift_hours * 60,
                "meal_break_minutes": 30,
                "break_window_start_minute": 120,
                "break_window_end_minute": 300
            }
        ),
        source=RuleSource(
            type="state_law",
            policy_doc_id=f"state_law_{state.lower()}"
        )
    )


def create_max_hours_rule(
    employment_type: EmploymentType,
    max_hours: int
) -> Rule:
    """Create max weekly hours rule"""
    return Rule(
        rule_id=f"max_hours_{employment_type.lower()}",
        name=f"Max weekly hours ({employment_type})",
        description=f"{employment_type} employees limited to {max_hours}h/week",
        hard=True,
        priority=100,
        constraint=Constraint(
            constraint_type="MAX_HOURS_PER_WEEK",
            applies_to=AppliesTo(employment_types=[employment_type]),
            hard=True,
            priority=100,
            params={"max_hours": max_hours}
        ),
        source=RuleSource(type="corporate")
    )
