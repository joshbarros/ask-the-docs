# Architecture — Whisper Pipeline

Turn a meeting transcript into a summary and a list of action items.

## Diagram

```mermaid
flowchart LR
  A[audio] -->|STT: Whisper / API| TR[transcript]
  TR --> SU["summarize (LLM JSON, or heuristic fallback)"]
  SU --> OUT["{ summary, action_items }"]
```

## Components

| Component | Responsibility |
|-----------|----------------|
| STT (external) | Produce the transcript (Whisper or any API) |
| Summarizer | Concise summary + commitments (LLM) |
| Fallback | First sentences + sentences with will/should/need |

## Key decisions

- **Separate STT from NLP** — transcription is a pluggable step, not the product.
- **Action items, not just a summary** — the value is who committed to what.
- **Deterministic fallback** — works without a key by extracting commitment sentences.
