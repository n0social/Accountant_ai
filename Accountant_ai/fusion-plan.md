# Model fusion plan (MergeKit)

This repository’s **fusion lab** work lives in [`merges/`](../merges/) and [`scripts/`](../scripts/). MergeKit only fuses models that share the **same architecture and tensor shapes** (`model_type`, `hidden_size`, `num_hidden_layers`, `vocab_size`, etc.). A Qwen3-8B CPA model cannot be weight-merged with Qwen2-7B IFRS, Phi-3.5-mini, Qwen3-14B bookkeeper, or vision/OCR adapters.

**Product implication:** Fusing open “accountant” checkpoints is **orthogonal** to the dual-mode app architecture. Production still uses **router + 8B personal + 14B business** ([huggingface-models.md](./huggingface-models.md)). Fusion is how we build a stronger **single 8B fast checkpoint** for routing and light finance tasks.

---

## What CAN fuse (recommended cluster)

### Qwen3-8B “accountant supreme” (3-way + CPA base)

Same geometry as `Qwen/Qwen3-8B` (36 layers, hidden 4096):

| Model | Role |
| --- | --- |
| [AudCor/cpa-qwen3-8b-v0](https://huggingface.co/AudCor/cpa-qwen3-8b-v0) | CPA persona, GAAP/IFRS/tax/audit education |
| [alykassem/Qwen3-8B_risky-finance-mix](https://huggingface.co/alykassem/Qwen3-8B_risky-finance-mix) | Finance mix |
| [TakdanaiHF/DeepSeek-R1-0528-Qwen3-8B-Finance](https://huggingface.co/TakdanaiHF/DeepSeek-R1-0528-Qwen3-8B-Finance) | Chain-of-thought finance |

Recipe: [`merges/accountant-supreme-qwen3-8b.yaml`](../merges/accountant-supreme-qwen3-8b.yaml) (TIES, CPA-weighted base).

**Optional 3-way with Kuvera (product-facing):** Kuvera shares Group A geometry. You *could* add `Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1` to a merge recipe, but **dilutes** PFM empathy vs bookkeeping/CPA bias. Prefer:

- **Fused supreme** for router + finance reasoning + light tax education  
- **Separate Kuvera** checkpoint for coaching route only  

Or a conservative tone merge: `0.7 * Qwen3-8B-Instruct + 0.3 * Kuvera` (custom yaml—not checked in; copy supreme recipe and swap models).

**Outcomes of a successful 8B fuse:** One ~16 GB VRAM (bf16) checkpoint that broadens finance reasoning and CPA wording without loading three adapters. Tradeoff: blended behavior—**bake-off before** replacing separate Instruct + Kuvera + CPA sidecar.

Fallback if TIES hurts journal formatting: [`merges/accountant-supreme-qwen3-8b-model-stock.yaml`](../merges/accountant-supreme-qwen3-8b-model-stock.yaml).

### Qwen2-7B IFRS cluster

Includes [dbands/Qwen2-7B-Instruct-IFRS-Accountant-16B](https://huggingface.co/dbands/Qwen2-7B-Instruct-IFRS-Accountant-16B):

[`merges/ifrs-finance-qwen2-7b.yaml`](../merges/ifrs-finance-qwen2-7b.yaml)

Use when IFRS/GL posting experiments matter; **different family** from Qwen3-8B product stack.

### Qwen3-14B finance-only pair

Mergeable 14B pair (finance-focused). Full bookkeeper on HF is often **GGUF-only**; use merged 14B for finance reasoning, dedicated bookkeeper adapter for SMB chat.

[`merges/finance-qwen3-14b.yaml`](../merges/finance-qwen3-14b.yaml)

**Cannot** merge 14B weights with 8B supreme output.

---

## What CANNOT fuse together

| Model / trap | Why |
| --- | --- |
| `steve-nguyen/aai-accountant-tt133-v1.1` | Qwen3 **4B** (`hidden_size=2560`) |
| `Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper-gguf` | GGUF / artifacts — not full safetensors for MergeKit merge-in |
| `mombalam/clearledgr-llama-financial-ai` | LoRA adapter only |
| `dbands/Phi-3.5-mini-IFRS-Accountant` | Phi / Llama family |
| Kuvera + 14B bookkeeper | Cross-size |
| 8B PFM + 14B bookkeeping “one network” | Different `hidden_size` / layer counts |
| DragonLLM Open Finance 8B | Often gated — HF token if added to a recipe |

Run compatibility scan:

```bash
python scripts/check_merge_groups.py
```

---

## MoE alternative (same geometry, separate experts)

Keep separate fine-tunes as **experts** (more VRAM at inference, usually better than sloppy cross-size mashups):

[`merges/accountant-moe-qwen3-8b.yaml`](../merges/accountant-moe-qwen3-8b.yaml)

```bash
python scripts/run_moe.py merges/accountant-moe-qwen3-8b.yaml ./output/accountant-moe-qwen3-8b --load-in-8bit
```

---

## Droplet vs serverless

| Approach | When |
|----------|------|
| **GPU droplet (recommended for MergeKit)** | One-time or periodic merges need **32GB+ RAM**, ~20GB disk for 8B weights, optional `--lazy-unpickle`. Predictable for batch `run_merge.py`. |
| **Serverless GPU (HF Inference, modal, etc.)** | **Inference** of finished checkpoints (vLLM/llama.cpp), not ideal for multi-model merge jobs that download 3–4 full weights. |
| **Local laptop** | Smoke-test GGUF quants; full TIES merge painful below 32GB RAM. |

After merge on a droplet: upload artifact to **private** HF repo; point prod inference at that revision.

---

## Hardware (merge + inference)

| Recipe | Rough merge RAM | Inference (bf16) |
| --- | --- | --- |
| Qwen3-8B TIES | 32GB+ (lazy helps) | ~16GB VRAM |
| Qwen2-7B TIES | 24GB+ | ~14GB VRAM |
| Qwen3-14B TIES | 48GB+ | ~28GB VRAM |
| Qwen3-8B MoE (3 experts) | 32GB+ build | ~48GB+ VRAM (all experts resident) |

---

## After merging

1. Smoke-test GL prompts (debits = credits, IFRS vs GAAP wording).  
2. Run personal + business bake-off ([eval-and-next-steps.md](./eval-and-next-steps.md)).  
3. Upload private HF repo; document recipe hash in release notes.  
4. Production bookkeeping still pairs model with **deterministic** ledger code—merged LLMs can hallucinate amounts.