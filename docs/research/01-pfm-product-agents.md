# Research 01 — PFM product & finance specialist agents

**Scope:** Consumer personal finance app (reports, goals, NL queries, spending/saving insights). Not bank API vendors. Not model selection.

**Status:** Complete (feeds planning synthesis with research 02 connectivity + research 03 models).

## Architecture principle

**Deterministic truth layer first** (SQL rollups, savings rate, runway, debt math, goals pace) → **tool-using LLM** narrates, compares, prioritizes → **guardrails** (number traceability, advice boundaries, disclaimers).

Transaction memos are **untrusted** for prompts; amounts come from tools only.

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

## Agent tools (core)

`get_accounts`, `get_transactions`, `aggregate_spending`, `get_net_worth`, `get_recurrings`, `get_goals`, `compute_savings_rate`, `compute_runway`, `compare_periods`, `simulate_extra_savings`, `simulate_debt_payoff`, `evaluate_503020`, `calculate` (on tool outputs only), `policy_check` (educate vs refuse vs human referral).

## Advice boundary

**OK:** savings rate, 50/30/20 gap, debt avalanche/snowball **math** on user balances, subscription burden, goal pace.  
**Refuse / refer:** stock picks, tax positions, insurance/estate, personalized “you should invest in X.”

## Evaluation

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

## Competitive pattern

Monarch / Copilot / Origin: **grounded numbers**; Copilot adds **user-approved** automation; Origin adds **proactive rule checks** + forecasting engines. MVP wedge: **never wrong about math** + subs + one goal + weekly recap.