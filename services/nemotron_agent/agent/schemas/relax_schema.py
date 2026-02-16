"""
Schema for relaxation suggestions
"""

from pydantic import BaseModel, Field
from typing import List, Optional


class RelaxationOption(BaseModel):
    """Single relaxation suggestion"""
    type: str = Field(
        description="Type: RELAX_SOFT_RULE, EXTEND_HOURS, HIRE_TEMP, REDUCE_COVERAGE, etc."
    )
    rule_id: Optional[str] = None
    description: str = Field(description="Detailed explanation of what to relax")
    impact: str = Field(description="Expected impact on schedule feasibility")
    cost_estimate: Optional[float] = None
    affected_employees: Optional[List[str]] = None
    priority: int = Field(ge=1, le=10, description="1-10, higher = better option")


class RelaxationSuggestions(BaseModel):
    """Collection of relaxation options"""
    scenario: str = Field(description="Brief description of infeasibility")
    suggestions: List[RelaxationOption] = Field(max_length=5)
    recommended: Optional[str] = Field(
        default=None,
        description="Type of recommended relaxation"
    )


# Common relaxation type constants
RELAXATION_TYPES = {
    "RELAX_SOFT_RULE": "Lower priority of a soft constraint",
    "EXTEND_HOURS": "Allow employee to work additional hours",
    "HIRE_TEMP": "Hire temporary worker",
    "REDUCE_COVERAGE": "Lower minimum staffing requirement",
    "ALLOW_OVERLAP": "Allow shift overlaps",
    "SPLIT_SHIFT": "Allow split shifts",
    "REDUCE_REST": "Reduce rest time between shifts (carefully)",
    "WAIVE_PREFERENCE": "Override specific employee preference",
    "ALLOW_CONSECUTIVE": "Allow more consecutive work days",
    "REDUCE_BREAK": "Reduce break duration (within legal limits)"
}


def create_standard_relaxation(
    relax_type: str,
    description: str,
    impact: str,
    priority: int = 5,
    **kwargs
) -> RelaxationOption:
    """Helper to create standard relaxation option"""
    return RelaxationOption(
        type=relax_type,
        description=description,
        impact=impact,
        priority=priority,
        **kwargs
    )
