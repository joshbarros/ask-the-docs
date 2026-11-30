# Architecture — eval-harness

A reusable LLM eval harness: golden sets, multiple scorers, and a CI gate.

## Diagram

```mermaid
flowchart LR
  G["golden.jsonl"] --> EV[harness]
  P["predictions.jsonl"] --> EV
  EV --> SC["scorers: exact · keywords · recall"]
  SC --> R{"rate >= gate?"}
  R -- no --> F["exit 1 (fail build)"]
  R -- yes --> OK["exit 0 (pass)"]
```

## Components

| Component | Responsibility |
|-----------|----------------|
| Golden set | Cases with `expected` and/or `must_include` |
| Predictions | Model outputs keyed by case id |
| Scorers | Pluggable, mapped to real failure modes |
| Gate | The exit code is the gate |

## Key decisions

- **The exit code is the product** — `0` above threshold, `1` below; wire it into CI.
- **Keywords over exact match** — real answers are paraphrases; exact match is brittle.
- **Add a scorer per failure mode** — if a metric never changes a decision, delete it.
