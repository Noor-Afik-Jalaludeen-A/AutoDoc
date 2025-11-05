from __future__ import annotations

from typing import List, Tuple

from sklearn.metrics.pairwise import cosine_similarity  # type: ignore

from api.models import ChunkEmbedding, CodeChunk
from .embeddings import embed_texts


def search_similar_chunks(repository_id: int, query: str, top_k: int = 5) -> List[Tuple[CodeChunk, float]]:
    vectors = [e.vector for e in ChunkEmbedding.objects.filter(chunk__repository_id=repository_id).select_related("chunk")]  # type: ignore
    chunks = [e.chunk for e in ChunkEmbedding.objects.filter(chunk__repository_id=repository_id).select_related("chunk")]  # type: ignore
    if not vectors:
        return []
    qv = embed_texts([query])[0]
    sims = cosine_similarity([qv], vectors)[0]
    paired = list(zip(chunks, sims))
    paired.sort(key=lambda x: x[1], reverse=True)
    return paired[:top_k]





