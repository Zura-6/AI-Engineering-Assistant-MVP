"""Pydantic schemas for the Engineering Research Assistant workflow."""

from pydantic import BaseModel, Field

from app.schemas.search import SourceCitation


class ResearchRequest(BaseModel):
    """Input for the Engineering Research Assistant workflow."""

    question: str = Field(..., min_length=3, max_length=4000)
    top_k: int = Field(default=6, ge=1, le=20)
    min_score: float = Field(default=0.2, ge=0.0, le=1.0)


class ResearchStep(BaseModel):
    """Status record for an explicit step in the research workflow."""

    step_number: int
    name: str
    status: str
    detail: str


class ResearchResponse(BaseModel):
    """Structured findings and citations returned by POST /api/research."""

    question: str
    status: str
    steps: list[ResearchStep]
    summary: str
    key_findings: list[str]
    gaps_and_limitations: list[str]
    sources: list[SourceCitation]

