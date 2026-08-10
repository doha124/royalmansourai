from __future__ import annotations
from typing import List, Tuple
from sentence_transformers import SentenceTransformer
try:
    from sentence_transformers import CrossEncoder
except Exception:
    CrossEncoder = None
import numpy as np


class Reranker:
    """Reranker using a Cross-Encoder when available, otherwise falls back to embedding cosine."""

    DEFAULT_CROSS_ENCODER = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    DEFAULT_EMBEDDING = "paraphrase-multilingual-MiniLM-L12-v2"

    def __init__(self, cross_model: str | None = None):
        self.cross_model_name = cross_model or self.DEFAULT_CROSS_ENCODER
        self.cross = None
        if CrossEncoder is not None:
            try:
                self.cross = CrossEncoder(self.cross_model_name)
            except Exception:
                self.cross = None
        # fallback embedder
        self.embedder = SentenceTransformer(self.DEFAULT_EMBEDDING)

    def rerank(self, query: str, documents: List[str]) -> List[Tuple[str, float]]:
        if not documents:
            return []

        if self.cross is not None:
            pairs = [[query, doc] for doc in documents]
            scores = self.cross.predict(pairs)
            scored = list(zip(documents, [float(s) for s in scores]))
            scored.sort(key=lambda x: x[1], reverse=True)
            return scored

        # fallback: use embedding cosine
        q_emb = self.embedder.encode([query], show_progress_bar=False)[0]
        doc_embs = self.embedder.encode(documents, show_progress_bar=False)
        def cosine(a, b):
            a = np.array(a); b = np.array(b)
            denom = (np.linalg.norm(a) * np.linalg.norm(b))
            return float((a @ b) / denom) if denom else 0.0

        scored = [(doc, cosine(q_emb, d)) for doc, d in zip(documents, doc_embs)]
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored
