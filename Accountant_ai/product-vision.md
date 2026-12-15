# Product vision — dual-mode finance specialist

**Audience:** Individuals and households scaling to sole props and SMBs (roughly 1–20 seats). **Not** enterprise ERP, payroll filing, or licensed tax advice.

## One platform, two modes

| Dimension | Personal (`mode=personal`) | Business (`mode=business`) |
|-----------|---------------------------|----------------------------|
| **User** | Household, individual investor | Founder, bookkeeper, light ops |
| **Data** | Bank/card, investments, goals | Business accounts, invoices, vendor spend, simple chart of accounts |
| **Reports** | Spend/save, net worth, goals, positions | Cash flow, P&L-style, runway, AP/AR **light**, vendor rollups |
| **Boundaries** | No stock picks; tax = education | No autonomous GL **posting**; multi-entity later |

## Architecture principle

**Deterministic truth layer first** (SQL rollups, savings rate, runway, debt math, goals pace, trial balance) → **tool-using LLM** narrates, compares, prioritizes → **guardrails** (number traceability, advice boundaries, disclaimers).

Transaction memos are **untrusted** for prompts; amounts come from tools only.

## Mobile + connectivity (summary)

US-first consumer and SMB app: **Plaid** for bank, card, and investments; **SnapTrade** for broker gap-fill; **OFX/QFX + CSV** into the same normalized schema. Details: [data-and-agents.md](./data-and-agents.md).

## MVP order (8–12 weeks)

1. **Ledger truth** — sync, transfer/CC exclusion, categorization + rules  
2. **Dashboards** — P&L, cashflow, net worth, savings rate, one emergency-fund goal  
3. **Specialist v1** — tool-grounded chat + disclaimers + golden questions  
4. **Recurrings** — subscriptions total + price changes  
5. **Recap** — weekly push/email  
6. **Goals + light what-if** — multi-goals, +$X/mo scenarios, 50/30/20 framing  

Defer: MCP export, proactive action inbox, Monte Carlo, investment drift, peer benchmarks.

## P0 backlog (abbreviated)

- Transfer-safe aggregation, rules-based categorization  
- Monthly P&L, net worth, e-fund goal  
- Specialist chat with **data-as-of** timestamp  
- Subscription detection + weekly recap  
- Number traceability in agent pipeline  

## Competitive pattern

Monarch / Copilot / Origin: **grounded numbers**; Copilot adds **user-approved** automation; Origin adds **proactive rule checks** + forecasting. MVP wedge: **never wrong about math** + subs + one goal + weekly recap.

## Model strategy (high level)

- **HF default (scale / privacy):** `Qwen3-8B-Instruct` router + **Kuvera** (personal coaching) + **Qwen3-14B bookkeeper** (SMB). See [huggingface-models.md](./huggingface-models.md).
- **Optional smart lane:** Frontier APIs for the hardest planning turns (see synthesis in eval doc).
- **Fusion lab:** Optional weighted merge within **Qwen3-8B** geometry for a single fast checkpoint—see [fusion-plan.md](./fusion-plan.md).

## Scale path

| Stage | Product | Model sizing |
|-------|---------|----------------|
| S1 | Banking + goals + recap | 8B router + tools |
| S2 | + investments, coaching | 8B + Kuvera on coaching intent |
| S3 | Personal + business in one login | 8B personal + 14B business |
| S4 | SMB seats, roles, CoA | Same weights; tenant CoA in tools |
| S5 | Multi-entity (later) | 14B or MoE narrative on **uploaded** statements; entity truth in DB |

## Planning decisions for Sky

1. **HF-primary vs hybrid API** for year one (privacy, cost, latency).
2. **Subscription pricing** vs expected Plaid Items + SnapTrade connections per user.
3. **Investment depth** in P1 vs MVP cash + Plaid positions only.
4. **Eval methodology** — BudgetBench-style zero wrong figures + custom golden prompts ([eval-and-next-steps.md](./eval-and-next-steps.md)).