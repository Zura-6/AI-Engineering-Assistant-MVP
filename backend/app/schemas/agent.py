"""Pydantic schemas for the tool-using AI Engineering Research Agent."""

from typing import Any, Literal
from pydantic import BaseModel, Field

from app.schemas.search import SourceCitation


class SearchKBArgs(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=12)


class GetDocDetailsArgs(BaseModel):
    document_id: str = Field(..., min_length=1, max_length=64)


class RetrieveSectionsArgs(BaseModel):
    document_id: str = Field(..., min_length=1, max_length=64)
    start_chunk: int = Field(default=0, ge=0, le=5000)
    limit: int = Field(default=4, ge=1, le=10)


class CompareSectionsArgs(BaseModel):
    doc_id_a: str = Field(..., min_length=1, max_length=64)
    doc_id_b: str = Field(..., min_length=1, max_length=64)
    topic: str = Field(..., min_length=2, max_length=500)


class ToolCallLog(BaseModel):
    """Observable record of a single tool invocation by the research agent."""

    iteration: int
    tool_name: str
    arguments: dict[str, Any]
    rationale: str = ""
    status: Literal["completed", "failed", "rejected"]
    duration_ms: int
    result_summary: str
    error: str | None = None


class AgentResearchReport(BaseModel):
    """Structured technical research report produced by the agent."""

    research_question: str
    methodology: str
    findings: list[str]
    supporting_evidence: list[str]
    source_references: list[SourceCitation]
    unanswered_questions: list[str]
    limitations: list[str]
    conclusion: str


class AgentResearchRequest(BaseModel):
    """Request payload for running the tool-using research agent."""

    question: str = Field(..., min_length=3, max_length=4000)
    max_iterations: int = Field(default=4, ge=1, le=8)
    timeout_seconds: float = Field(default=90.0, ge=5.0, le=300.0)


class AgentResearchResponse(BaseModel):
    """Observable result of an agent research run."""

    run_id: str
    status: Literal["completed", "insufficient_evidence", "cancelled", "timed_out", "failed"]
    iterations_executed: int
    plan: list[str]
    tool_calls: list[ToolCallLog]
    report: AgentResearchReport

