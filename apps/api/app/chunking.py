from __future__ import annotations

import re

_HEADING = re.compile(r"\n(?=#{1,6}\s)")


def chunk_fixed(text: str, size: int, overlap: int) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    parts: list[str] = []
    i, n = 0, len(text)
    while i < n:
        parts.append(text[i : i + size])
        if i + size >= n:
            break
        i += max(1, size - overlap)
    return parts


def chunk_markdown(text: str, size: int = 600, overlap: int = 100) -> list[str]:
    """Heading-aware chunking: keep each markdown section (heading + body) intact,
    merge blocks up to `size` chars, hard-split only when a single block is too long."""
    text = text.replace("\r\n", "\n").strip()
    if not text:
        return []
    out: list[str] = []
    for sec in _HEADING.split(text):
        blocks = [b.strip() for b in re.split(r"\n{2,}", sec) if b.strip()]
        cur = ""
        for b in blocks:
            b = re.sub(r"[ \t]+", " ", b)
            if len(cur) + len(b) + 2 <= size:
                cur = (cur + "\n\n" + b).strip()
            else:
                if cur:
                    out.append(cur)
                while len(b) > size:
                    out.append(b[:size])
                    b = b[max(1, size - overlap) :]
                cur = b
        if cur:
            out.append(cur)
    return out or chunk_fixed(text, size, overlap)
