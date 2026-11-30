"""Pydantic schemas for health and AI connectivity endpoints."""

from pydantic import BaseModel


class HealthResponse(BaseModel):
    """Basic service health status."""

    status: str
    app_name: str
    environment: str


class AIHealthResponse(BaseModel):
    """Ollama and model availability status."""

    status: str
    ollama_reachable: bool
    ollama_base_url: str
    chat_model: str
    chat_model_available: bool
    embed_model: str
    embed_model_available: bool
    available_models: list[str]
    message: str

