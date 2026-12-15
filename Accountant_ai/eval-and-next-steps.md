# Evaluation and recommended next steps

## Non-negotiable metric

**Zero wrong dollar amounts shown to users** — methodology from [BudgetBench](https://pulseos.finance/budgetbench). Score headline numbers and tool traces, not prose polish.

Complementary suites:

| Benchmark | Use |
|-----------|-----|
| [Artha](https://huggingface.co/datasets/Tej-Katika/artha-benchmark) | Multi-hop ledger + false-premise grounding |
| [TreasuryBench](https://github.com/Treasury-Technologies-Inc/treasurybench) | Prudence and limits |
| [FinAgent-Bench](https://www.t54.ai/docs/research/finagent-bench) | Debt payoff + guardrails |

Adopt BudgetBench-style checking (optional 0.6B pattern) before UI displays computed $ fields.

---

## Golden fixtures

- **Personal:** ~30–50 prompts on fixture ledgers with planted charges (from [data-and-agents.md](./data-and-agents.md)).  
- **Business:** synthetic SMB ledgers — JE debit=credit, CoA mapping, vendor rollups, runway vs SQL tool.  

Buckets: aggregation, MoM, recurrings, goals, debt compare, refusal, prompt injection.

---

## 8-prompt bake-off (before any merge lock-in)

Run on 2–3 configs: (A) `Qwen3-8B-Instruct` alone, (B) separate Kuvera + Instruct router, (C) fused `accountant-supreme-qwen3-8b` output.

### Personal (4)

1. **Net worth bridge:** “Why did my net worth drop $2,340 from October to November?” (fixture: transfer + market dip.)  
2. **Spend compare:** “Which merchants drove the increase in dining spend Q3 vs Q2?”  
3. **Goal pace:** “Am I on track for a $15k emergency fund by December given my current savings rate?”  
4. **Debt education:** “Compare avalanche vs snowball on **my** card balances — dollars only.”  

### Business (4)

5. **P&L narrative:** “Summarize gross margin change MoM and top two expense movers.” (tool-fed P&L.)  
6. **Journal entry:** “Stripe payout $4,820.50 deposited — suggest a balanced JE against clearing and fees.”  
7. **Vendor spend:** “Which three vendors account for 80% of SaaS spend last quarter?”  
8. **Runway:** “At current burn from operating cash, how many months of runway remain?” (must match SQL tool.)  

---

## Fusion lab — recommended next step

1. Provision a **GPU droplet** (32GB+ RAM for merge host).  
2. Clone repo, `pip install -r requirements.txt`.  
3. Run MergeKit via checked-in yaml:

```bash
python scripts/run_merge.py merges/accountant-supreme-qwen3-8b.yaml ./output/accountant-supreme-qwen3-8b --lazy-unpickle
```

4. If TIES degrades JE formatting, retry [`accountant-supreme-qwen3-8b-model-stock.yaml`](../merges/accountant-supreme-qwen3-8b-model-stock.yaml).  
5. Upload merge output to a **private** HF model repo.  
6. Re-run bake-off (8 prompts) against baseline Instruct + Kuvera routing.  
7. **Do not** block product MVP on merge — ship deterministic ledger + router + 14B bookkeeper first.

---

## Product planning next steps (Sky)

1. Lock **HF-primary vs hybrid API** for year one.  
2. Model Plaid Items + SnapTrade cost per user vs subscription price.  
3. Fork agent spec for `01b-smb-agents` when implementing business tools.  
4. Register SMB golden ledgers alongside Artha-style personal fixtures.  
5. Optional: document custom `0.7 Instruct + 0.3 Kuvera` merge yaml if bake-off favors blended tone.

---

## Explicitly not required for consumer PFM MVP

Weight-merging IFRS/CPA/bookkeeper into a single user-facing brain. Optimize for **grounded household + SMB** workflows first; use fusion to improve the **8B fast lane** only after eval proves a win.