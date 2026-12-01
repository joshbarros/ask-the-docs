from __future__ import annotations

import json

import httpx

from app.config import settings
from app.guardrails import check_input, guard_output
from app.retrieve import retriever

SYSTEM = (
    "You are 'Ask the Docs', a grounded Q&A assistant. Answer ONLY from the provided context. "
    "Cite every claim with the [id] of the chunk that supports it, e.g. '... [rag:2]'. "
    "If the context does not contain the answer, say so explicitly. Keep answers concise."
)


def _sources(hits: list[dict]) -> list[dict]:
    return [{"id": h["id"], "source": h["source"]} for h in hits]


def _fallback(question: str, hits: list[dict]) -> dict:
    if not hits:
        return {"answer": "No relevant document found for that question.", "sources": [], "mode": "fallback"}
    text, _ = guard_output(hits[0]["text"])
    return {"answer": text, "sources": _sources(hits), "mode": "fallback"}


async def answer(question: str) -> dict:
    ok, reason = check_input(question)
    if not ok:
        return {"answer": f"Request blocked by guardrails: {reason}.", "sources": [], "mode": "guardrail"}

    hits = retriever.search(question, k=4)
    if not settings.llm_enabled:
        return _fallback(question, hits)

    ctx = "\n\n".join(f"[{h['id']}] (source: {h['source']})\n{h['text']}" for h in hits)
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {question}"},
    ]
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{settings.openrouter_base}/chat/completions",
                headers={
                    "authorization": f"Bearer {settings.openrouter_api_key}",
                    "content-type": "application/json",
                },
                json={"model": settings.openrouter_model, "messages": messages, "temperature": 0.2, "max_tokens": 500},
            )
            resp.raise_for_status()
            data = resp.json()
        reply = data["choices"][0]["message"]["content"]
        reply, redacted = guard_output(reply)
        out = {
            "answer": reply,
            "sources": _sources(hits),
            "mode": "llm",
            "model": settings.openrouter_model,
        }
        if redacted:
            out["redacted"] = redacted
        return out
    except Exception as exc:  # noqa: BLE001 - degrade gracefully, never break the UI
        fb = _fallback(question, hits)
        return {
            "answer": f"{fb['answer']}\n\n(LLM unavailable: {type(exc).__name__})",
            "sources": _sources(hits),
            "mode": "fallback",
        }


def _sse(obj: dict) -> str:
    return f"data: {json.dumps(obj)}\n\n"


async def answer_stream(question: str):
    ok, reason = check_input(question)
    if not ok:
        yield _sse({"type": "delta", "text": f"Request blocked by guardrails: {reason}."})
        yield _sse({"type": "done", "sources": [], "mode": "guardrail"})
        return

    hits = retriever.search(question, k=4)
    if not settings.llm_enabled:
        fb = _fallback(question, hits)
        yield _sse({"type": "delta", "text": fb["answer"]})
        yield _sse({"type": "done", "sources": _sources(hits), "mode": "fallback"})
        return

    ctx = "\n\n".join(f"[{h['id']}] (source: {h['source']})\n{h['text']}" for h in hits)
    messages = [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": f"Context:\n{ctx}\n\nQuestion: {question}"},
    ]
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            async with client.stream(
                "POST",
                f"{settings.openrouter_base}/chat/completions",
                headers={
                    "authorization": f"Bearer {settings.openrouter_api_key}",
                    "content-type": "application/json",
                },
                json={
                    "model": settings.openrouter_model,
                    "messages": messages,
                    "temperature": 0.2,
                    "max_tokens": 500,
                    "stream": True,
                },
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line or not line.startswith("data: "):
                        continue
                    payload = line[6:].strip()
                    if payload == "[DONE]":
                        break
                    try:
                        d = json.loads(payload)
                    except json.JSONDecodeError:
                        continue
                    delta = (d.get("choices") or [{}])[0].get("delta", {}).get("content")
                    if delta:
                        yield _sse({"type": "delta", "text": delta})
        yield _sse({"type": "done", "sources": _sources(hits), "mode": "llm", "model": settings.openrouter_model})
    except Exception as exc:  # noqa: BLE001
        fb = _fallback(question, hits)
        yield _sse({"type": "delta", "text": fb["answer"]})
        yield _sse({"type": "done", "sources": _sources(hits), "mode": "fallback", "error": type(exc).__name__})
