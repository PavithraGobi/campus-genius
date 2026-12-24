"""Embeddings from the hosted Gemini API (no local model, so it fits small servers).

Output size is 1024 to match the `vector(1024)` column. gemini-embedding-2 takes
the task as a text prefix, so documents and queries are formatted differently.
Vectors are not compatible with the old bge-m3 ones: see scripts/reembed.py.
"""

from app.core.config import settings
from app.services.llm_client import LLMUnavailableError, gemini_post

BATCH_SIZE = 50


class EmbeddingService:
    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Embed document chunks, one vector per text, in order."""
        return self._embed([f"title: none | text: {t}" for t in texts])

    def embed_query(self, query: str) -> list[float]:
        return self._embed([f"task: question answering | query: {query}"])[0]

    def _embed(self, texts: list[str]) -> list[list[float]]:
        model = settings.embedding_model
        vectors: list[list[float]] = []
        for start in range(0, len(texts), BATCH_SIZE):
            batch = texts[start : start + BATCH_SIZE]
            data = gemini_post(
                model,
                "batchEmbedContents",
                {
                    "requests": [
                        {
                            "model": f"models/{model}",
                            "content": {"parts": [{"text": text}]},
                            "outputDimensionality": settings.embedding_dimensions,
                        }
                        for text in batch
                    ]
                },
            )
            got = [item["values"] for item in data.get("embeddings", [])]
            if len(got) != len(batch) or any(len(v) != settings.embedding_dimensions for v in got):
                raise LLMUnavailableError("The embedding service returned an unexpected result.")
            vectors.extend(got)
        return vectors


embedding_service = EmbeddingService()
