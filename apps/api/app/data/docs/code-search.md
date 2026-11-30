# Architecture — code-search

Local, dependency-free code search: walks a repo, chunks files, ranks with BM25.

## Diagram

```mermaid
flowchart LR
  D[repo dir] --> W["walk + filter by extension"]
  W --> C["chunk by lines (40 / 10 overlap)"]
  C --> B["BM25 index"]
  Q[query] --> B
  B --> R["ranked: path:start-end + snippet"]
```

## Components

| Component | Responsibility |
|-----------|----------------|
| Walker | Recurse, skip `.git`/`node_modules`/`.venv` |
| Chunker | Overlapping line windows per file |
| BM25 | Rank chunks by term relevance |
| CLI | `python -m app <dir> "<query>"` |

## Key decisions

- **Chunks, not lines** — ranking a window beats grepping single lines.
- **Zero dependencies** — runs anywhere Python does; no index server.
- **Lexical first** — embeddings can slot behind the same `search()` later.
