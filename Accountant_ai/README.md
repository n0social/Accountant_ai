# Accountant_ai — vertical case study

**Accountant_ai** is the first product vertical in this repository: a **personal + SMB finance specialist**—banking, investments, goals, spend/save reports for households, and cash flow, P&L-style views, light bookkeeping, and vendor spend for small businesses. The product stays **deterministic-first** (ledger SQL and validators own every dollar); open models handle routing, categorization, narrative, and education.

This repo’s broader mission is **model fusion**: finding which Hugging Face finance fine-tunes share architecture, merging them safely with [MergeKit](https://github.com/arcee-ai/mergekit), and documenting what cannot be fused. Accountant_ai is where that work meets a real UX (mobile + Plaid, dual `personal` / `business` modes).

## Documents

| File | Contents |
|------|----------|
| [product-vision.md](./product-vision.md) | Dual-mode product, MVP spine, mobile + goals |
| [data-and-agents.md](./data-and-agents.md) | Plaid / SnapTrade stack, agent tools, truth layer |
| [huggingface-models.md](./huggingface-models.md) | HF model families, router + specialists, deprioritized models |
| [fusion-plan.md](./fusion-plan.md) | What can merge (Qwen3-8B cluster), what cannot, repo recipes |
| [eval-and-next-steps.md](./eval-and-next-steps.md) | Bake-off prompts, benchmarks, MergeKit on a droplet |

## Repo-wide fusion tooling

Merge recipes and scripts live at the repository root (not under this folder):

- [`../merges/`](../merges/) — MergeKit YAML recipes
- [`../scripts/`](../scripts/) — `run_merge.py`, `run_moe.py`, `check_merge_groups.py`
- [`../requirements.txt`](../requirements.txt) — Python deps for local merge runs

Quick start (Qwen3-8B “accountant supreme” cluster):

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_merge.py merges/accountant-supreme-qwen3-8b.yaml ./output/accountant-supreme-qwen3-8b --lazy-unpickle
```

After merging, smoke-test journal prompts, upload to a **private** HF repo, and pair checkpoints with deterministic ledger code in production.