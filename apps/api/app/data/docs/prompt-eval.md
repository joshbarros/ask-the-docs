# Architecture — prompt-eval

A/B evaluate prompt variants against a golden set and pick a winner — with a gate.

## Diagram

```mermaid
flowchart LR
  V["variants A / B"] --> R["runner (LLM or mock)"]
  G["golden cases"] --> R
  R --> S["score per variant"]
  S --> W{"winner + gate"}
  W --> OUT["best variant + pass rates"]
```

## Components

| Component | Responsibility |
|-----------|----------------|
| Variants | Named prompt templates |
| Runner | Pluggable `(question, prompt) -> output` |
| Scorer | `must_include` keyword match per case |
| Winner | Highest pass rate; below gate = not shippable |

## Key decisions

- **Runner is pluggable** — same harness works with a mock in CI and a real LLM in prod.
- **Win-rate, not vibes** — "which prompt is better" becomes a table.
- **Gate per variant** — a variant below the bar is a fail even if it's the best one.
