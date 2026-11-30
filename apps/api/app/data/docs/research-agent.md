# Architecture — Research Agent

A multi-step research agent: plan sub-questions → gather evidence → synthesize a cited answer.

## Diagram

```mermaid
flowchart LR
  Q[question] --> P["plan (2-3 sub-questions)"]
  P --> G1["gather: sq1"]
  P --> G2["gather: sq2"]
  P --> G3["gather: sq3"]
  G1 --> S[synthesize]
  G2 --> S
  G3 --> S
  S --> A["answer + citations"]
  S --> T["steps trace (auditable)"]
```

## Components

| Component | Responsibility |
|-----------|----------------|
| Planner | Decompose the question (LLM or heuristic) |
| Gatherer | Retrieve evidence per sub-question (BM25) |
| Synthesizer | Combine evidence into one cited answer |
| Trace | Exposes the steps for audit |

## Key decisions

- **Decompose, then retrieve** — multi-hop questions retrieve better as sub-questions.
- **Show your work** — the `steps` trace makes the agent auditable, not a black box.
- **Heuristic fallback** — without a key it still plans (by splitting) and returns top evidence.
