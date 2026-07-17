"""Embedder interface (PRD §7.4). Cross-platform; stub for tests/CI, sentence-transformers
for the real path. Prefix rules live in config, never baked into code."""
from __future__ import annotations

import hashlib
import math
from typing import Literal, Protocol, Sequence

from ..config import EmbeddingConfig

Kind = Literal["query", "document"]


class Embedder(Protocol):
    dim: int
    def embed(self, texts: Sequence[str], kind: Kind = "document") -> list[list[float]]: ...


def _normalize(v: list[float]) -> list[float]:
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


class StubEmbedder:
    """Deterministic hashing embedder: token → dim bucket. Similar text → similar vector.

    Good enough for tests and an offline demo; no model download. NOT for real quality."""

    def __init__(self, dim: int = 768):
        self.dim = dim

    def embed(self, texts: Sequence[str], kind: Kind = "document") -> list[list[float]]:
        out: list[list[float]] = []
        for text in texts:
            vec = [0.0] * self.dim
            for tok in text.lower().split():
                h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
                vec[h % self.dim] += 1.0
                # a second bucket adds resolution / reduces collisions
                vec[(h // self.dim) % self.dim] += 0.5
            out.append(_normalize(vec))
        return out


class SentenceTransformerEmbedder:
    """Real embedder (PRD §7.4). Lazy import so the heavy stack is optional."""

    def __init__(self, cfg: EmbeddingConfig):
        from sentence_transformers import SentenceTransformer  # lazy
        self.cfg = cfg
        self.model = SentenceTransformer(cfg.name, trust_remote_code=True)
        self.dim = self.model.get_sentence_embedding_dimension()

    def embed(self, texts: Sequence[str], kind: Kind = "document") -> list[list[float]]:
        prefix = self.cfg.query_prefix if kind == "query" else self.cfg.document_prefix
        prefixed = [f"{prefix}{t}" for t in texts]
        embs = self.model.encode(prefixed, normalize_embeddings=True)
        return [list(map(float, e)) for e in embs]


def get_embedder(cfg: EmbeddingConfig) -> Embedder:
    if cfg.runtime == "sentence-transformers":
        return SentenceTransformerEmbedder(cfg)
    return StubEmbedder(dim=cfg.dim)
