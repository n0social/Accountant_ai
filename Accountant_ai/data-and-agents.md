# Data plane and finance specialist agents

**Status:** Planning complete for MVP connectivity and agent shape. **Scope:** US-first bank/card/investments; SMB business accounts on the same normalized ledger.

## MVP data stack

| Layer | Choice | Why |
|-------|--------|-----|
| Bank + card | [Plaid](https://plaid.com/docs/) Transactions (+ optional Recurring, Enrich) | Self-serve sandbox, mobile SDKs, `/transactions/sync`, webhooks |
| Investments (same UX) | Plaid Investments | One vendor; subset of institutions vs bank tx |
| Brokerage gap-fill | [SnapTrade](https://snaptrade.com/brokerage-api) | ~45+ brokers; optional tax lots; not bank aggregation |
| Fallback | OFX/QFX + CSV → same normalized schema | Credit unions, unsupported brokers, migration |

**Optional parallel eval:** Finicity sandbox; at scale add **Akoya** for OAuth-heavy bank volume.

## Architecture

Mobile (link_token only) → your API → webhooks + sync workers → **normalized** `connections`, `accounts`, `transactions`, `positions`, `securities`, `sync_cursors`.

Treat **bank Items** and **broker connections** as separate types; unify downstream.

## Regulation (US)

- **CFPB 1033:** tailwind for **depository + credit card** data over time; compliance dates uncertain.
- **Not in 1033 scope:** standalone brokerage/retirement → still aggregator/OAuth market.
- MVP: **read-only aggregation**; avoid payment initiation until product/legal ready.

## Unit economics

- Plaid: cost per **Item × product** (multiple banks = multiple Items).
- SnapTrade: per connected user + monthly minimum.
- Model **linked institutions per user** before subscription pricing.

## What APIs do not provide

Complete tax lots, wash-sale logic, future income/rent (forecast inputs), real estate, self-custody crypto, perfect categorization, EOD-delayed holdings prices.

---

## Agent architecture (deterministic-first)

**Pipeline:** deterministic ledger SQL → fast model for route/categorize/(optional) figure-check → specialist model for narrative → optional frontier API for hard planning turns.

One model is not enough; [BudgetBench](https://pulseos.finance/budgetbench) shows raw 8B + tools can still surface wrong figures without rules/checker.

### Core tools (personal)

`get_accounts`, `get_transactions`, `aggregate_spending`, `get_net_worth`, `get_recurrings`, `get_goals`, `compute_savings_rate`, `compute_runway`, `compare_periods`, `simulate_extra_savings`, `simulate_debt_payoff`, `evaluate_503020`, `calculate` (on tool outputs only), `policy_check` (educate vs refuse vs human referral).

### Business extensions (when `mode=business`)

`get_trial_balance`, `suggest_journal_entry`, `classify_expense`, `vendor_spend`, `compute_runway` (operating cash), GL coding via micro-classifier ([huggingface-models.md](./huggingface-models.md)).

### Advice boundary

**OK:** savings rate, 50/30/20 gap, debt avalanche/snowball **math** on user balances, subscription burden, goal pace.  
**Refuse / refer:** stock picks, tax positions, insurance/estate, personalized “you should invest in X.”

**Business:** draft journal entries only; human approve before posting; no payroll filing.

## Evaluation hooks

- Golden set (~30–50) on **fixture ledgers** with planted charges  
- Score **headline numbers** + tool traceability, not prose  
- Buckets: aggregation, MoM, recurrings, goals, debt compare, refusal, injection  

## Example prompts the specialist must ace

1. Why did net worth drop this month (bridge)?  
2. Groceries Q3 vs Q2 and which store drove it  
3. On track for $15k e-fund by December?  
4. Subscriptions and YoY price increases  
5. Cut dining $200/mo → effect on down-payment goal  
6. Avalanche vs snowball on *my* cards (interest comparison only)  
7. Savings rate vs my 20% target  
8. Overspend vs budget + where to reallocate (read-only unless user approves writes)  

## System diagram

```mermaid
flowchart TB
  subgraph client [Mobile]
    App[App UI + chat]
  end
  subgraph data [Data plane]
    Plaid[Plaid bank + invest]
    ST[SnapTrade brokers]
    Imp[OFX/CSV]
    DB[(Normalized ledger)]
  end
  subgraph brain [Specialist]
    Q8[Qwen3-8B route/cat]
    Spec[Kuvera or 14B bookkeeper]
    Tools[SQL aggregates + simulators]
  end
  App --> Plaid & ST & Imp
  Plaid & ST & Imp --> DB
  App --> Q8
  Q8 --> Spec
  Spec --> Tools
  Tools --> DB
  Tools --> App
```