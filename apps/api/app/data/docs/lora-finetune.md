# Architecture — LoRA finetune

A LoRA fine-tuning recipe: data prep, a real training script, and an eval.

## Diagram

```mermaid
flowchart LR
  D["data/sample.jsonl"] --> PR["prep: chat format + 80/20 split"]
  PR --> TRN["LoRA SFT (peft + trl) · GPU"]
  TRN --> AD[lora adapter]
  AD --> EV["eval: keyword recall + pass rate"]
  BASE[base model] --> TRN
  BASE --> EV
```

## Components

| Component | Responsibility |
|-----------|----------------|
| Prep | `{instruction, output}` → chat messages, train/eval split |
| Train | LoRA (r=16, q/v projections) via `peft` + `trl` — needs GPU |
| Eval | Keyword recall + pass rate to compare base vs adapter |

## Key decisions

- **Adapters, not full fine-tune** — cheaper, portable, easier to evaluate/rollback.
- **Prep and eval run in CI** — training needs compute, but the contract around it is tested.
- **Eval before and after** — an adapter that doesn't beat the base is noise.
