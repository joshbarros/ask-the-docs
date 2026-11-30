from __future__ import annotations

import threading

_model = None
_failed = False
_lock = threading.Lock()


def _load(model_name: str):
    """Lazily load a self-hosted cross-encoder (ONNX via fastembed, no torch).
    Returns None (and remembers the failure) so retrieval degrades gracefully."""
    global _model, _failed
    if _model is not None or _failed:
        return _model
    with _lock:
        if _model is None and not _failed:
            try:
                from fastembed.rerank.cross_encoder import TextCrossEncoder

                _model = TextCrossEncoder(model_name=model_name, cache_dir="/tmp/fastembed")
            except Exception:  # noqa: BLE001 - reranker is an enhancement, not a hard dep
                _failed = True
    return _model


def rerank(query: str, docs: list[str], model_name: str) -> list[float] | None:
    """Return one cross-encoder relevance score per doc, or None if unavailable."""
    if not docs:
        return None
    model = _load(model_name)
    if model is None:
        return None
    try:
        scores = list(model.rerank(query, docs))
        if len(scores) == len(docs):
            return [float(s) for s in scores]
    except Exception:  # noqa: BLE001
        return None
    return None
