import gc
from functools import lru_cache

from fastembed import TextEmbedding

from app.config import get_settings


@lru_cache(maxsize=1)
def get_embedding_model() -> TextEmbedding:
    settings = get_settings()
    # Lightweight ONNX runtime (~120MB RAM vs ~480MB for PyTorch + SentenceTransformers)
    return TextEmbedding(model_name=settings.embedding_model, threads=1)


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    settings = get_settings()
    model = get_embedding_model()
    batch_size = max(1, settings.embedding_batch_size)

    all_vectors: list[list[float]] = []

    for start in range(0, len(texts), batch_size):
        batch = texts[start : start + batch_size]
        vectors = list(model.embed(batch, batch_size=batch_size))
        all_vectors.extend([v.tolist() for v in vectors])

    gc.collect()
    return all_vectors


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
