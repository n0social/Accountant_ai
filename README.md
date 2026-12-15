# Model fusion lab

This repository explores **weight-level fusion** of open Hugging Face finance and accounting fine-tunes (primarily via [MergeKit](https://github.com/arcee-ai/mergekit)), documents what can and cannot be merged, and ships YAML recipes plus scripts to reproduce merges on a GPU host.

The first **vertical case study** is **[Accountant_ai/](./Accountant_ai/)** — a planned personal + SMB finance specialist (mobile, Plaid, dual `personal` / `business` modes, deterministic ledger first). Research that used to live on feature branches is consolidated there.

## Quick links

| Path | Purpose |
|------|---------|
| [Accountant_ai/README.md](./Accountant_ai/README.md) | Vertical overview + doc index |
| [Accountant_ai/fusion-plan.md](./Accountant_ai/fusion-plan.md) | Merge groups, traps, droplet notes |
| [merges/](./merges/) | MergeKit recipes (Qwen3-8B supreme, Qwen2-7B IFRS, Qwen3-14B, MoE) |
| [scripts/](./scripts/) | `run_merge.py`, `run_moe.py`, `check_merge_groups.py` |

## Run a merge (Qwen3-8B cluster)

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/run_merge.py merges/accountant-supreme-qwen3-8b.yaml ./output/accountant-supreme-qwen3-8b --lazy-unpickle
```

You cannot merge every “accountant” checkpoint into one network — see [Accountant_ai/fusion-plan.md](./Accountant_ai/fusion-plan.md). Prefer **router + specialists** for production UX; fusion improves optional unified **8B** fast checkpoints after bake-off.

## Legacy research path

Older planning docs were under `docs/research/` on feature branches. **Single source of truth:** [Accountant_ai/](./Accountant_ai/). If `docs/research/` exists locally, see [docs/research/README.md](./docs/research/README.md).