"""Health and AI connectivity API routes."""

from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.health import AIHealthResponse, HealthResponse
from app.services.ollama_service import OllamaService

router = APIRouter(tags=["Health"])


def get_ollama_service(settings: Settings = Depends(get_settings)) -> OllamaService:
    """Dependency provider for OllamaService."""
    return OllamaService(settings)


@router.get("/health", response_model=HealthResponse)
async def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Verify that the FastAPI backend is alive."""
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        environment=settings.app_env,
    )


@router.get("/health/ai", response_model=AIHealthResponse)
async def ai_health_check(
    ollama: OllamaService = Depends(get_ollama_service),
) -> AIHealthResponse:
    """Verify Ollama connectivity and required model availability."""
    result = await ollama.check_health()
    return AIHealthResponse(**result)

