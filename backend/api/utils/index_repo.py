from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable, List, Tuple

from django.db import transaction

from api.models import ChunkEmbedding, CodeChunk, Repository
from .embeddings import embed_texts


def _iter_code_files(repo_path: str) -> Iterable[Tuple[str, str]]:
    exts = (".py", ".js", ".jsx", ".ts", ".tsx", ".md")
    for root, _, files in os.walk(repo_path):
        for name in files:
            if name.startswith("."):
                continue
            if not name.lower().endswith(exts):
                continue
            path = str(Path(root) / name)
            try:
                content = Path(path).read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue
            yield path, content


def _chunk_lines(content: str, max_lines: int = 200, overlap: int = 20) -> List[Tuple[int, int, str]]:
    lines = content.splitlines()
    chunks: List[Tuple[int, int, str]] = []
    i = 0
    n = len(lines)
    while i < n:
        j = min(i + max_lines, n)
        chunk_text = "\n".join(lines[i:j])
        chunks.append((i + 1, j, chunk_text))
        if j == n:
            break
        i = j - overlap
        if i < 0:
            i = 0
    return chunks


@transaction.atomic
def index_repository(repository: Repository, repo_path: str) -> int:
    # Clear existing chunks (simple approach)
    CodeChunk.objects.filter(repository=repository).delete()

    chunk_records: List[CodeChunk] = []
    vectors_input: List[str] = []

    for full_path, content in _iter_code_files(repo_path):
        rel_path = str(Path(full_path).resolve())
        language = _detect_language(rel_path)
        for start, end, text in _chunk_lines(content):
            chunk_records.append(
                CodeChunk(
                    repository=repository,
                    path=rel_path,
                    start_line=start,
                    end_line=end,
                    language=language,
                    content=text,
                )
            )
            vectors_input.append(_embed_text_for_chunk(rel_path, start, end, text))

    CodeChunk.objects.bulk_create(chunk_records, batch_size=200)

    # Fetch created chunks in insertion order
    created = list(CodeChunk.objects.filter(repository=repository).order_by("id"))
    vectors = embed_texts(vectors_input)
    embeddings = [
        ChunkEmbedding(chunk=created[idx], vector=v, model="sentence-transformers/all-MiniLM-L6-v2")
        for idx, v in enumerate(vectors)
    ]
    ChunkEmbedding.objects.bulk_create(embeddings, batch_size=200)
    return len(created)


def _detect_language(path: str) -> str:
    p = path.lower()
    if p.endswith(".py"):
        return "python"
    if p.endswith(".ts") or p.endswith(".tsx"):
        return "typescript"
    if p.endswith(".js") or p.endswith(".jsx"):
        return "javascript"
    if p.endswith(".md"):
        return "markdown"
    return "text"


def _embed_text_for_chunk(path: str, start: int, end: int, text: str) -> str:
    header = f"FILE: {path}\nLINES: {start}-{end}\n\n"
    return header + text





