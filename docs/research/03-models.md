# Research 03 — Models for consumer finance specialist

**Status:** Complete. **Not** corporate accounting / IFRS merges.

## Eval benchmarks that match PFM (not AA corporate index)

| Benchmark | Use |
|-----------|-----|
| [Artha](https://huggingface.co/datasets/Tej-Katika/artha-benchmark) | Ledger multi-hop + false-premise grounding |
| [BudgetBench](https://pulseos.finance/budgetbench) | Never show wrong money figures |
| [TreasuryBench](https://github.com/Treasury-Technologies-Inc/treasurybench) | Household prudence, discovery, limits |
| [FinAgent-Bench](https://www.t54.ai/docs/research/finagent-bench) | Debt/payoff + guardrails |

[Artificial Analysis Finance Index](https://artificialanalysis.ai/indexes/finance-and-accounting) useful for **API tiering**, not PFM ground truth.

## Architecture (required)

**Deterministic ledger SQL first** → fast model for route/categorize/(optional) figure-check → **frontier API** for hard planning narrative.

One model is not enough; BudgetBench shows raw 8B + tools still show wrong figures without rules/checker.

## Tiered shortlist

### API (primary brain for planning)

1. **Claude Sonnet 5.5** — tool trajectories, prudence, multi-step “what should I do?”
2. **Gemini 3.1 Pro** — long RAG context, FinToolBench-class tool answers
3. **GPT-6.2 Sol / ChatGPT-class** — structured outputs, TreasuryBench-strong tier

Use **Opus / Astra / Fable Max** only for minority hard turns.

### Self-host (volume, privacy, routing)

- **Qwen3-8B-Instruct** — categorization, intent, tool routing (numbers still from backend).
- **Optional:** **Kuvera-8B-qwen3** for PFM coaching **tone** (not ledger truth).
- **Optional checker:** 0.6B pattern (BudgetBench-style) before displaying $ amounts.

### Deprioritize for core PFM

FinGPT/forecasters (markets), CPA-Qwen / IFRS / bookkeeper merges, Llama-Fin (institutional MCQ).

## Open HF worth A/B (secondary)

Kuvera-8B, ThinkTim21/FinPlan-1 (budget artifacts; math risk), Fin-o1-8B (explain math steps), LLM Open Finance 8B (policy RAG docs).

**Full HF-only comparison:** [05-huggingface-models.md](./05-huggingface-models.md).