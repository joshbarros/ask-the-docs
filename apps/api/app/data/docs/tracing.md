# Architecture — tracing

A lightweight LLM trace store: log every run, aggregate cost, latency and tool usage.

## Diagram

```mermaid
flowchart LR
  RUN["agent run"] --> L["tracer.log(model, tokens, latency, cost, tools)"]
  L --> J[("traces.jsonl · append-only")]
  J --> S["summary(): runs · cost · avg / max latency · tools"]
  S --> D["review / dashboard"]
```

## Components

| Component | Responsibility |
|-----------|----------------|
| Tracer | Append one JSON line per run |
| Records | Load all traces for analysis |
| Summary | Aggregate cost, latency, per-model and tool counts |

## Key decisions

- **JSONL, not a database** — ships anywhere, diff-able, zero infra.
- **Log the economics** — tokens + cost + latency per run, not just the prompt.
- **Replayable** — a run is data; you can re-read and re-analyze it forever.
