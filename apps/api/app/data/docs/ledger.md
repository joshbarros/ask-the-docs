# Architecture — Ledger

Usage metering and billing: record usage, compute invoices, handle Stripe-style webhooks.

## Diagram

```mermaid
flowchart LR
  U["usage event (account, units)"] --> M[meter]
  M --> I["invoice: 1000 free + $0.50/1k overage"]
  WH["stripe webhook"] --> P["update plan"]
  P --> I
  INV["invoice(account)"] --> BILL["{units, billable, amount_usd}"]
  I --> BILL
```

## Components

| Component | Responsibility |
|-----------|----------------|
| Meter | Accumulate metered units per account |
| Invoicer | Free tier + overage pricing |
| Webhook | Idempotent subscription state updates |

## Key decisions

- **Billing is auditable** — a deterministic function of recorded usage, not estimates.
- **Idempotent webhooks** — Stripe retries; state updates must be safe to repeat.
- **Verify signatures in prod** — the code is the logic; real deployments check the HMAC.
