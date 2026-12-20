"""OpenAI-compatible embeddings for the material index."""

import math

import httpx

from app.core.config import settings
from app.models.source import EMBEDDING_DIMENSIONS

BATCH_SIZE = 16


class EmbeddingError(Exception):
    """The provider could not produce embeddings for the requested model."""


class EmbeddingClient:
    async def embed(self, texts: list[str]) -> list[list[float]]:
        key = settings.embedding_api_key.get_secret_value()
        headers = {"Authorization": f"Bearer {key}"} if key else {}
        vectors: list[list[float]] = []
        try:
            async with httpx.AsyncClient(
                base_url=settings.embedding_base_url.rstrip("/") + "/", timeout=20
            ) as client:
                for start in range(0, len(texts), BATCH_SIZE):
                    batch = texts[start : start + BATCH_SIZE]
                    response = await client.post(
                        "embeddings",
                        json={"model": settings.embedding_model, "input": batch},
                        headers=headers,
                    )
                    response.raise_for_status()
                    data = sorted(response.json()["data"], key=lambda item: item["index"])
                    if [item["index"] for item in data] != list(range(len(batch))):
                        raise EmbeddingError("Embedding batch does not match the request")
                    for item in data:
                        vector = item["embedding"]
                        if not (
                            len(vector) == EMBEDDING_DIMENSIONS
                            and all(
                                type(value) in (float, int)
                                and abs(value) <= 3.4e38
                                and math.isfinite(value)
                                for value in vector
                            )
                            and any(abs(value) >= 1.2e-38 for value in vector)
                        ):
                            raise EmbeddingError(
                                "Embedding vector has invalid dimensions or values"
                            )
                        vectors.append([float(value) for value in vector])
        except (httpx.HTTPError, httpx.InvalidURL, ValueError, KeyError, TypeError) as exc:
            raise EmbeddingError("Embedding provider request failed") from exc
        return vectors
