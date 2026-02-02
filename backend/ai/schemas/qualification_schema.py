"""
Pydantic schema for qualification agent JSON output.
Alignment Directive: is_aligned for Christian retreat potential.
Personalization Directive: personalization_angle from verified website snippets only.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class QualificationResult(BaseModel):
    """Structured output from qualification agent; evidence-only, no hallucinations."""

    alignment_decision: str = Field(..., description="ALIGNED | NOT_ALIGNED | UNCLEAR")
    alignment_evidence: str = Field(..., min_length=10, description="Evidence from website content")
    alignment_score: float = Field(..., ge=0, le=100)
    org_type: str = Field(default="CHURCH", description="CHURCH | SCHOOL | FELLOWSHIP | ACADEMY | MINISTRY")
    size_estimation: str = Field(default="MEDIUM", description="SMALL | MEDIUM | LARGE | MEGA")
    priority_score: float = Field(..., ge=0, le=100)
    personalization_angle: str = Field(..., min_length=10, description="From verified snippets only")
    evidence_snippet: str = Field(..., max_length=500, description="Direct quote from website, max 500 chars")
