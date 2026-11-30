# Architecture — Operator

A tool-using agent harness: the model is the engine, the harness is the car.

## Diagram

```mermaid
flowchart LR
  U[user] --> AG["agent loop (bounded)"]
  AG -->|tool_call| T1[get_time]
  AG -->|tool_call| T2[calculator]
  AG -->|tool_call| T3[search_kb]
  AG -->|tool_call| T4[get_status]
  T1 --> AG
  T2 --> AG
  T3 --> AG
  T4 --> AG
  AG --> ANS["answer (tools used)"]
  AG -. "no key" .-> FB["deterministic fallback"]
  EV[evals] -. gate .-> CI[CI green]
```

## Components

| Component | Responsibility |
|-----------|----------------|
| Tool registry | JSON schemas + validated handlers |
| Loop | Bounded (`MAX_TOOL_STEPS`), retries, final answer |
| Fallback | Keyword router using the same tools |
| Evals | Golden set gate in CI |

## Key decisions

- **Errors are data** — a bad tool argument returns `{error}`, it never crashes the loop.
- **Autonomy scales with reversibility** — reads are free; risky actions would need approval gates.
- **Never dead-ends** — without a model key, a deterministic router still answers.
