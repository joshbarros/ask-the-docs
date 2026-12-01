from __future__ import annotations

import re

MAX_LEN = 4000

_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_CPF = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
_PHONE = re.compile(r"(?:\+55\s?)?(?:\(\d{2}\)\s?)?\d{4,5}[-\s]?\d{4}")
_INJECTION = re.compile(
    r"(ignore (all |the )?(previous|above) instructions|disregard .*instructions|"
    r"reveal .*system prompt|jailbreak|developer mode)",
    re.I,
)

_PII = [("email", _EMAIL), ("cpf", _CPF), ("phone", _PHONE)]


def redact_pii(text: str) -> tuple[str, list[str]]:
    found: list[str] = []
    out = text or ""
    for name, rx in _PII:
        if rx.search(out):
            found.append(name)
            out = rx.sub(f"[REDACTED_{name.upper()}]", out)
    return out, found


def check_input(question: str) -> tuple[bool, str]:
    q = (question or "").strip()
    if not q:
        return False, "empty question"
    if len(q) > MAX_LEN:
        return False, "question too long"
    if _INJECTION.search(q):
        return False, "prompt-injection pattern detected"
    return True, ""


def guard_output(text: str) -> tuple[str, list[str]]:
    redacted, found = redact_pii(text or "")
    return redacted, found
