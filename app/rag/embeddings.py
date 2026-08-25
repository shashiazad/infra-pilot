from functools import lru_cache
from typing import cast

from sentence_transformers import SentenceTransformer

EMBEDDING_MODEL = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    return cast(SentenceTransformer, SentenceTransformer(EMBEDDING_MODEL))


def embed_text(text: str) -> list[float]:
    vector = _get_model().encode(
        text,
        normalize_embeddings=True,
    )
    return vector.tolist()
