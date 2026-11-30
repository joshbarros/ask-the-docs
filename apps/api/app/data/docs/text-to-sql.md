# Architecture — Text-to-SQL

A safe Text-to-SQL agent: natural language → one validated `SELECT` over SQLite.

## Diagram

```mermaid
flowchart LR
  Q[question] --> S["schema introspection"]
  S --> L["LLM → SQL"]
  L --> G{"guard: single SELECT/WITH?"}
  G -- no --> X["reject (unsafe)"]
  G -- yes --> E["execute (read-only)"]
  E --> R["columns + rows (<= 50)"]
```

## Components

| Component | Responsibility |
|-----------|----------------|
| Schema | Introspect `sqlite_master`, seed a demo DB |
| Generator | Ask the model for one SQL statement |
| Guard | Allow only `SELECT`/`WITH`; block writes, DDL, multi-statement |
| Executor | Run read-only, cap rows |

## Key decisions

- **Safety before cleverness** — the guard rejects anything that mutates or chains statements.
- **Prompt with the real schema** — accuracy comes from ground truth, not guessing column names.
- **Cap the blast radius** — truncate rows and forbid DDL by construction.
