from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

from app.chunking import chunk_fixed, chunk_markdown
from app.config import settings
from app.embeddings import embed
from app.rerank import rerank

DATA_DIR = Path(__file__).parent / "data" / "docs"
_WORD = re.compile(r"[a-z0-9]+")


@dataclass
class Chunk:
    id: str
    source: str
    text: str


class Retriever:
    """Chunking + hybrid retrieval + reranking.

    BM25 (lexical) + cosine (embeddings) fused with RRF, then an optional
    self-hosted cross-encoder (fastembed / ONNX, no torch) reranks the top pool.
    Degrades gracefully: no embeddings -> BM25 only; no reranker -> fused order.
    """

    def __init__(
        self,
        docs_dir: Path = DATA_DIR,
        chunking: str | None = None,
        chunk_size: int | None = None,
        overlap: int | None = None,
        use_rerank: bool | None = None,
    ):
        self.chunking = chunking or settings.chunking
        self.chunk_size = chunk_size or settings.chunk_size
        self.overlap = overlap or settings.overlap
        self.use_rerank = settings.rerank_enabled if use_rerank is None else use_rerank
        self.chunks: list[Chunk] = []
        self._tok: list[list[str]] = []
        self._df: dict[str, int] = {}
        self._n = 0
        self._vecs: list[list[float]] | None = None
        self._embedded = False
        self._load(docs_dir)
        self._build()

    @staticmethod
    def _tokens(text: str) -> list[str]:
        return _WORD.findall(text.lower())

    @property
    def hybrid(self) -> bool:
        return self._vecs is not None

    def _chunk(self, text: str) -> list[str]:
        if self.chunking == "fixed":
            return chunk_fixed(text, self.chunk_size, self.overlap)
        return chunk_markdown(text, self.chunk_size, self.overlap)

    def _load(self, docs_dir: Path) -> None:
        if not docs_dir.exists():
            return
        for p in sorted(docs_dir.glob("*.md")):
            txt = p.read_text(encoding="utf-8")
            for j, part in enumerate(self._chunk(txt)):
                self.chunks.append(Chunk(id=f"{p.stem}:{j}", source=p.name, text=part))

    def _build(self) -> None:
        self._tok = [self._tokens(c.text) for c in self.chunks]
        self._n = len(self._tok)
        self._df = {}
        for toks in self._tok:
            for t in set(toks):
                self._df[t] = self._df.get(t, 0) + 1

    def add(self, title: str, text: str) -> None:
        safe = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "doc"
        for j, part in enumerate(self._chunk(text)):
            self.chunks.append(Chunk(id=f"{safe}:{j}", source=title, text=part))
        self._build()
        self._embedded = False

    def _ensure_vectors(self) -> None:
        if self._embedded or not settings.embeddings_enabled:
            return
        self._embedded = True
        vecs = embed([c.text for c in self.chunks])
        if vecs and len(vecs) == len(self.chunks):
            self._vecs = vecs

    def _bm25_scores(self, query: str, limit: int = 20) -> list[tuple[float, int]]:
        q = self._tokens(query)
        if not q or not self.chunks:
            return []
        avgdl = sum(len(t) for t in self._tok) / max(self._n, 1)
        k1, b = 1.5, 0.75
        scored: list[tuple[float, int]] = []
        for i, toks in enumerate(self._tok):
            dl = len(toks)
            s = 0.0
            for term in q:
                tf = toks.count(term)
                if not tf:
                    continue
                idf = math.log(1 + (self._n - self._df.get(term, 0) + 0.5) / (self._df.get(term, 0) + 0.5))
                s += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * dl / avgdl))
            if s > 0:
                scored.append((s, i))
        scored.sort(reverse=True)
        return scored[:limit]

    def _cosine_scores(self, query: str, limit: int = 20) -> list[tuple[float, int]]:
        if not self._vecs:
            return []
        qv = embed([query])
        if not qv:
            return []
        q = qv[0]
        scored = [(sum(a * b for a, b in zip(q, v)), i) for i, v in enumerate(self._vecs)]
        scored.sort(reverse=True)
        return scored[:limit]

    def search(self, query: str, k: int = 4) -> list[dict]:
        self._ensure_vectors()
        bm25 = self._bm25_scores(query, limit=40)
        if self._vecs:
            cos = self._cosine_scores(query, limit=40)
            rrf: dict[int, float] = {}
            for rank, (_, i) in enumerate(bm25):
                rrf[i] = rrf.get(i, 0.0) + 1 / (60 + rank + 1)
            for rank, (_, i) in enumerate(cos):
                rrf[i] = rrf.get(i, 0.0) + 1 / (60 + rank + 1)
            ranked = [i for i, _ in sorted(rrf.items(), key=lambda x: x[1], reverse=True)]
            score_of = {i: round(s, 4) for i, s in rrf.items()}
        else:
            ranked = [i for _, i in bm25]
            score_of = {i: round(s, 3) for s, i in bm25}

        if not ranked:
            return []

        if self.use_rerank and len(ranked) > k:
            pool = ranked[: max(k, settings.rerank_pool)]
            rs = rerank(query, [self.chunks[i].text for i in pool], settings.rerank_model)
            if rs:
                reranked = [i for _, i in sorted(zip(rs, pool), key=lambda x: x[0], reverse=True)]
                ranked = reranked + ranked[len(pool) :]

        return [
            {
                "id": self.chunks[i].id,
                "source": self.chunks[i].source,
                "score": score_of.get(i, 0),
                "text": self.chunks[i].text,
            }
            for i in ranked[:k]
        ]


retriever = Retriever()
