# Accountant AI — merge open Hugging Face accountant models

You **cannot** merge every “accountant” checkpoint on Hugging Face into **one** neural network. MergeKit only fuses models that share the **same architecture and tensor shapes** (same `model_type`, `hidden_size`, `num_hidden_layers`, `vocab_size`, etc.). A Qwen3-8B CPA model cannot be weight-merged with Qwen2-7B IFRS, Phi-3.5-mini, Qwen3-14B bookkeeper, or vision/OCR adapters.

What you *can* do is pick the **largest compatible cluster** and merge those into a single “supreme” checkpoint—or build a **Qwen3 MoE** that keeps one expert per specialty.

## Recommended: one merged “accountant supreme” (Qwen3-8B)

This is the best open combo that includes a **CPA/accounting** fine-tune plus strong finance reasoning models, all on **Qwen3-8B**:

| Model | Role |
| --- | --- |
| [AudCor/cpa-qwen3-8b-v0](https://huggingface.co/AudCor/cpa-qwen3-8b-v0) | CPA persona, GAAP/IFRS/tax/audit |
| [alykassem/Qwen3-8B_risky-finance-mix](https://huggingface.co/alykassem/Qwen3-8B_risky-finance-mix) | Finance mix |
| [TakdanaiHF/DeepSeek-R1-0528-Qwen3-8B-Finance](https://huggingface.co/TakdanaiHF/DeepSeek-R1-0528-Qwen3-8B-Finance) | Chain-of-thought finance |

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# ~20GB disk for weights; 32GB+ RAM recommended (use --lazy-unpickle)
python scripts/run_merge.py merges/accountant-supreme-qwen3-8b.yaml ./output/accountant-supreme-qwen3-8b --lazy-unpickle
```

Try `merges/accountant-supreme-qwen3-8b-model-stock.yaml` if TIES degrades formatting on journal entries.

## IFRS-focused merge (Qwen2-7B)

Includes [dbands/Qwen2-7B-Instruct-IFRS-Accountant-16B](https://huggingface.co/dbands/Qwen2-7B-Instruct-IFRS-Accountant-16B) (experimental, IFRS/GL posting):

```bash
python scripts/run_merge.py merges/ifrs-finance-qwen2-7b.yaml ./output/ifrs-finance-qwen2-7b --lazy-unpickle
```

## Larger model (Qwen3-14B finance only)

Full **bookkeeper** weights on HF are often **GGUF-only** (not mergeable safetensors). The mergeable 14B pair is finance-focused:

```bash
python scripts/run_merge.py merges/finance-qwen3-14b.yaml ./output/finance-qwen3-14b --lazy-unpickle
```

## MoE: three specialists, one served model

Keeps separate fine-tunes as **experts** (more VRAM at inference, usually better than a sloppy 7B+8B+14B weight mashup):

```bash
python scripts/run_moe.py merges/accountant-moe-qwen3-8b.yaml ./output/accountant-moe-qwen3-8b --load-in-8bit
```

## See what merges with what

```bash
python scripts/check_merge_groups.py
```

## What does *not* merge together (common traps)

| Model | Why it’s out |
| --- | --- |
| `steve-nguyen/aai-accountant-tt133-v1.1` | Qwen3 **4B** (`hidden_size=2560`), not 8B |
| `Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper-gguf` | GGUF / adapter artifacts, not full safetensors for MergeKit |
| `mombalam/clearledgr-llama-financial-ai` | LoRA adapter only |
| `dbands/Phi-3.5-mini-IFRS-Accountant` | Phi / Llama family, different from Qwen |
| DragonLLM Open Finance 8B | Often gated; use HF token if you add it to a recipe |

## After merging

1. Smoke-test GL prompts (debits = credits, IFRS vs GAAP wording).
2. Upload to a **private** HF repo; financial fine-tunes are not a substitute for licensed review.
3. For production bookkeeping, still pair the model with **deterministic** ledger code—merged LLMs can still hallucinate amounts.

## Hardware

| Recipe | Rough merge RAM | Inference (bf16) |
| --- | --- | --- |
| Qwen3-8B TIES | 32GB+ (lazy helps) | ~16GB VRAM |
| Qwen2-7B TIES | 24GB+ | ~14GB VRAM |
| Qwen3-14B TIES | 48GB+ | ~28GB VRAM |
| Qwen3-8B MoE (3 experts) | 32GB+ build | ~48GB+ VRAM (all experts resident) |

Use `--cuda` on `run_merge.py` when you have a GPU; merges are CPU-safe but slow.