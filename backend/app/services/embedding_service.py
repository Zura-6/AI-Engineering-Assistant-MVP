"""Service for generating text embeddings via Ollama."""

from app.core.logging import get_logger
from app.services.ollama_service import OllamaService

logger = get_logger(__name__)


class EmbeddingService:
    """Generates vector embeddings for document chunks and search queries."""

    def __init__(self, ollama_service: OllamaService) -> None:
        self._ollama = ollama_service

    async def embed_query(self, query: str) -> list[float]:
        """Generate an embedding vector for a user search query."""
        return await self._ollama.generate_embedding(query)

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Generate embedding vectors for a sequence of document chunks."""
        embeddings: list[list[float]] = []
        for idx, text in enumerate(texts):
            vector = await self._ollama.generate_embedding(text)
            embeddings.append(vector)
            if (idx + 1) % 20 == 0:
                logger.info("Generated embeddings for %d/%d chunks", idx + 1, len(texts))
        return embeddings

