from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

import numpy as np

from voice_rag.config import settings


@dataclass
class Document:
    text: str
    metadata: dict
    embedding: np.ndarray


class VectorStore:
    def __init__(self) -> None:
        self.documents: list[Document] = []

    @staticmethod
    def _embed(text: str) -> np.ndarray:
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        vector = np.zeros(512, dtype=np.float32)
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:2], "little") % len(vector)
            vector[index] += 1.0
        norm = np.linalg.norm(vector)
        return vector / norm if norm else vector

    def add_text(self, text: str, metadata: dict | None = None) -> int:
        metadata = metadata or {}
        start = 0
        added = 0
        while start < len(text):
            chunk = text[start:start + settings.chunk_size].strip()
            if chunk:
                self.documents.append(Document(chunk, metadata | {"chunk": added}, self._embed(chunk)))
                added += 1
            start += settings.chunk_size - settings.chunk_overlap
        return added

    def search(self, query: str, top_k: int | None = None) -> list[tuple[Document, float]]:
        if not self.documents:
            return []
        query_vector = self._embed(query)
        scored = [
            (document, float(np.dot(query_vector, document.embedding)))
            for document in self.documents
        ]
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k or settings.top_k]
