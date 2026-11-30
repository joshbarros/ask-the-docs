# Architecture — Support Copilot

Classify a support ticket and draft a grounded reply from a knowledge base.

## Diagram

```mermaid
flowchart LR
  T[ticket text] --> CL["classify: category + priority"]
  T --> RT["retrieve relevant KB articles"]
  RT --> DR["draft reply (LLM or fallback)"]
  CL --> OUT["{classification, reply, sources}"]
  DR --> OUT
```

## Components

| Component | Responsibility |
|-----------|----------------|
| Classifier | Keyword category + urgency priority |
| Retriever | Lexical overlap over KB articles |
| Drafter | Concise reply grounded in the articles |
| Fallback | Top KB article when no model key |

## Key decisions

- **Ground the reply** — no invented policies; it cites the KB article it used.
- **Cheap triage first** — classification is heuristic and free; the LLM only drafts.
- **Never dead-ends** — no key → still returns classification + top article.
