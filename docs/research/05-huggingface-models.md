# Research 05 — Hugging Face open models (PFM specialist)

**Status:** Complete (Dec 2025).  
**Scope:** Consumer **personal finance / PFM** only — banking + investments insights, goals, spending/saving chat. **Not** corporate accounting, IFRS, or CPA bookkeeper merges.  
**Companion docs:** [03-models](./03-models.md) (tiered stack) · [04-synthesis](./04-synthesis.md) (product defaults).

**Method:** Hugging Face Hub search (`huggingface_hub` API, Dec 2025) across tags/queries: `personal_finance`, Kuvera, Fin-o1, FinPlan, Open Finance, Qwen3 finance, bookkeeper, budget, PFM, FinGPT, financial advice; manual verification of model cards (README, `base_model`, safetensors vs GGUF-only).

---

## Executive summary

| Tier | Recommendation |
|------|----------------|
| **Primary chat specialist (8B–14B, server)** | **`Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1`** — only mainstream HF checkpoint trained end-to-end for **household** advice (Reddit-scale PFM + behavioral framing). Always pair with **deterministic ledger/tools**; never sole source of dollar figures. |
| **Routing / categorization (small)** | **`Qwen/Qwen3-0.6B-Instruct`** or **`Qwen/Qwen3-1.7B-Instruct`** for intent/merchant/tags; optional **`khazarai/Personal-Finance-R2`** (1.7B, Kuvera dataset) for PFM-flavored classification. |
| **Optional tone / niche fine-tunes** | **`theprint/PersonalFinance-Llama3.2-3B`** (3B PFM Q&A); **`ThinkTim21/FinPlan-1`** (budget spreadsheet / savings-plan artifacts — verify math). |
| **Merge vs single** | **Prefer a single PFM checkpoint (Kuvera v0.2.1)** + separate **Qwen3-8B-Instruct** for tool JSON. **Do not** weight-merge Kuvera with Fin-o1 / RinKana / Open Finance / bookkeeper — geometry may match, objectives conflict. |
| **Avoid** | IFRS/CPA/bookkeeper merges, FinGPT forecasters, Llama-Fin MCQ, GGUF-only repos if you need merge/SFT, Fin-o1 as *primary* PFM chat without tools. |

---

## Architecture reminder (non-negotiable for PFM)

Same as [03-models](./03-models.md): **SQL/ledger truth → small model (route/cat) → specialist LLM (narrative/planning) → optional figure checker.** BudgetBench-class evals show raw 8B + tools still surface wrong money without a trust layer.

For an **HF-only** product path, the specialist slot is **Kuvera-8B** (or **Qwen3-14B-Instruct** if you need stronger general reasoning and will LoRA on your own PFM data later) — not a merged “finance omnibus.”

---

## Candidate catalog (serious HF checkpoints)

Legend: **PFM fit** = usefulness for household banking/investing app chat (not sell-side/corporate). **Merge** = same weight geometry as `Qwen/Qwen3-8B` for SLERP/TIES/DARE (full finetunes on same arch).

| Model | Size | Base arch | License | Trained for | Safetensors | PFM fit | Merge (Qwen3-8B) |
|-------|------|-----------|---------|-------------|-------------|---------|------------------|
| **Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1** | 8B | Qwen3-8B | MIT | ~19k Reddit PFM queries, behaviorally grounded responses ([arXiv:2509.14180](https://arxiv.org/abs/2509.14180)) | Yes | **High** | Yes (self) |
| **Qwen/Qwen3-8B-Instruct** | 8B | Qwen3 | Apache-2.0 | General instruct + tools; finance via RAG/tools | Yes | **High** (as router/tool brain) | Base reference |
| **Qwen/Qwen3-14B-Instruct** | 14B | Qwen3 | Apache-2.0 | Stronger general reasoning / longer context | Yes | **Medium–High** (needs PFM LoRA or Kuvera-style data) | No (14B layer shapes) |
| **khazarai/Personal-Finance-R2** | 1.7B | Qwen3-1.7B | Apache-2.0 | Kuvera-PersonalFinance-V2.1, conversational PFM | Yes | **Medium** (edge/route) | No |
| **theprint/PersonalFinance-Llama3.2-3B** | 3B | Llama 3.2 3B Instruct | Llama 3.2 | `theprint/PersonalFinance` instruction Q&A | Yes | **Medium** | No |
| **ThinkTim21/FinPlan-1** | 8B | Fino1-8B → Llama 3.1 8B | (card: MIT lineage) | Budget spreadsheets (Python), STM/LTM savings plans | Yes | **Medium** (narrow; math risk) | No |
| **db5kb/financial-advice-llm-Llama-3.1-8B-Instruct** | 8B | Llama 3.1 8B Instruct | GPL-3.0 | Synthetic structured budgeting / profile advice | Yes | **Medium** | No |
| **OVHaiLLM/Qwen-Open-Finance-R-8B** | 8B | Qwen3-8B (reasoning variant) | Apache-2.0 | Regulatory/reporting, FR/DE/EN finance,RAG ([blog](https://huggingface.co/blog/OVHaiLLM/llm-open-finance-models)) | Yes | **Low–Medium** | Yes, **not recommended** |
| **OVHaiLLM/Llama-Open-Finance-8B** | 8B | Llama 3.1 8B | Llama 3.1 | Same initiative; institutional finance + translation | Yes | **Low** | No |
| **TheFinAI/Fin-o1-8B** | 8B | Qwen3-8B | Apache-2.0 | Financial **CoT** / FinQA-style corporate reasoning (GRPO) | Yes | **Low** (explainer only) | Yes, **avoid merge** |
| **TheFinAI/Fin-o1-14B** | 14B | Qwen3-14B | Apache-2.0 | Same family, larger | Yes | **Low** | No |
| **TheFinAI/Fino1-8B** / **FinPlan-1 base** | 8B | Llama 3.1 8B | Llama 3.1 | FinQA reasoning paths | Yes | **Low** | No |
| **RinKana/Qwen3-8B-finance-V1.0.1-Merged-V2** | 8B | Qwen3-8B (Unsloth) | Apache-2.0 | Synthetic **institutional** finance reasoning merge | Yes | **Low** | Yes, **avoid** |
| **sll0107/Qwen3-8B-finance-v2** | 8B | Qwen3-8B | Apache-2.0 | Multilingual financial NLU (QA, sentiment, topics) | Yes | **Low–Medium** | Yes, weak PFM signal |
| **SUFE-AIFLM-Lab/Fin-R1** | 7B | Qwen2.5-7B-Instruct | Apache-2.0 | Chinese enterprise finance reasoning (banking/compliance) | Yes | **Low** | No |
| **Salesforce/Llama-Fin-8B** | 8B | Llama 3 8B | CC-BY-4.0 | Financial **MCQ** / knowledge eval | PyTorch bin | **Low** | No |
| **Akhil-Theerthala/Kuvera-14B-v0.1.0** | 14B | DeepSeek-R1-Distill-Qwen-14B | MIT | PFM (older Kuvera line) | Yes | **Medium–High** | No |
| **Jackrong/Soren-Qwen3-4B-Instruct-Finance-v1** | 4B | Qwen3-4B-Instruct | Apache-2.0 | Finance instruct SFT | Yes | **Low–Medium** | No |
| **iravikr/qwen3-0.6b-finance-india** | 0.6B | Qwen3-0.6B | Apache-2.0 | India budget/finance locale | Yes | **Low** (locale niche) | No |
| **dbands/Qwen2-7B-Instruct-IFRS-Accountant-16B** | ~16B merged | Qwen2 7B + IFRS adapter story | Apache-2.0 | **IFRS / accountant** | Yes | **Avoid** | No |
| **Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper** | 14B | Qwen3-14B | Apache-2.0 | Bookkeeping / GL (corporate) | Yes* | **Avoid** | No |
| **FinGPT/*** forecaster / sentiment LoRAs | 7–8B | Various | Mixed | **Markets** forecasting, sentiment | Often LoRA/GGUF | **Avoid** (PFM MVP) | — |
| **mradermacher/*-GGUF**, **TheBloke/***, most Kuvera GGUF mirrors | — | — | — | Inference-only quantizations | GGUF only | Use for **infer**, not train/merge | — |

\*Some bookkeeper repos may be gated on Hub; GGUF mirrors exist but do not support merge training.

### Hub search notes (Dec 2025)

- **`tag:personal_finance`**: Kuvera family dominates intentional PFM training; many hits are GGUF mirrors (`mradermacher/`, `bartowski/`).
- **“LLM Open Finance”**: Collection `OVHaiLLM/llm-open-finance` — strong for **compliance/RAG/translation**, weak for “why did my dining spend spike?”
- **“bookkeeper” / “IFRS” / “accountant merge”**: Qwen3-14B bookkeeper, CPA-Qwen2.5, IFRS-accountant merges — **misaligned** with Sky’s consumer app ([04-synthesis](./04-synthesis.md) already deprioritizes these).
- **FinPlan-1**: Explicit PFM planning scope; base is **Llama/Fino1**, not Qwen3 — fine for a **sidecar** “export budget CSV” skill, not merge target.

---

## Tier recommendations (HF-only product path)

### 1. Primary chat specialist (8B–14B server-side)

| Priority | Checkpoint | Why |
|----------|------------|-----|
| **1** | `Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1` | Only well-documented **PFM-native** 8B with public dataset (`Kuvera-PersonalFinance-V2.1`). |
| **2** | `Qwen/Qwen3-8B-Instruct` | Best **tool-calling / JSON** hygiene when Kuvera drifts; use as “smart lane” if you LoRA later. |
| **3** | `Qwen/Qwen3-14B-Instruct` | If 48GB+ or Q4 on 24GB; better multi-step **narrative** after tools return facts. |
| **4** | `Akhil-Theerthala/Kuvera-14B-v0.1.0` | PFM-tuned but **different arch** (14B distill); pick only if 8B Kuvera is insufficient **and** you accept separate deployment. |

**Not primary:** Fin-o1 (corporate math CoT), Open Finance (institutional), Fin-R1 (enterprise CN), RinKana merge (trading desk tone).

### 2. Routing / categorization (small, high volume)

| Role | Checkpoint |
|------|------------|
| **Default** | `Qwen/Qwen3-0.6B-Instruct` or `Qwen/Qwen3-1.7B-Instruct` — intent (`spending_query` / `goal_progress` / `investment_allocation` / `general_education`), merchant category hints, safety routing. |
| **PFM-flavored small** | `khazarai/Personal-Finance-R2` (1.7B, Kuvera data) — optional A/B vs bare Qwen3-1.7B. |
| **Figure / pattern checker (optional)** | `Qwen/Qwen3-0.6B` fine-tune on your “display gate” labels (BudgetBench-style), or rules-first. |

### 3. Optional tone / advice fine-tunes

| Checkpoint | Use |
|------------|-----|
| `Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1` | Default warmer coaching voice **after** SQL aggregates attached to prompt. |
| `theprint/PersonalFinance-Llama3.2-3B` | Ultra-cheap FAQ/education on device or CPU; not for portfolio math. |
| `ThinkTim21/FinPlan-1` | Generate **budget workbook code** / savings target templates; **recompute all numbers** in app code. |
| `db5kb/financial-advice-llm-Llama-3.1-8B-Instruct` | Structured “advice card” layout experiments (GPL — license review if shipped). |

### 4. Explicit avoid list

| Category | Examples | Reason |
|----------|----------|--------|
| **Accountant / IFRS / CPA** | `dbands/Qwen2-7B-Instruct-IFRS-Accountant-16B`, `dragonbox-ai/CPA-Qwen2.5-7B-Instruct`, `qwen3-14b-bookkeeper` | Corporate reporting; hurts consumer tone and product focus. |
| **FinGPT forecast-only** | `FinGPT/fingpt-forecaster_*`, crypto/forex FinGPT variants | Market prediction, not household ledger PFM. |
| **Institutional MCQ** | `Salesforce/Llama-Fin-8B`, `ChanceFocus/finma-*` | Benchmark trivia, not Plaid-driven chat. |
| **GGUF-only without safetensors** | Most `mradermacher/*`, `bartowski/*` Kuvera/Fin-o1 quants | Fine for **llama.cpp** inference; **cannot** merge or continued SFT without pulling upstream safetensors. |
| **Fin-o1 as solo chat brain** | `TheFinAI/Fin-o1-8B` | Strong on FinQA-style steps; aggressive investment framing for STM goals unless tool-gated. |

---

## Merging HF models (Sky’s Qwen3-8B geometry question)

### Who shares `Qwen/Qwen3-8B` geometry?

These are **candidates for weight merging** (same layer shapes, same tokenizer):

- `Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1` (full FT, PFM)
- `Akhil-Theerthala/Kuvera-8B-v0.1.0` (older dataset; prefer v0.2.1)
- `TheFinAI/Fin-o1-8B` (corporate reasoning)
- `OVHaiLLM/Qwen-Open-Finance-R-8B` (institutional + RAG)
- `sll0107/Qwen3-8B-finance-v2` (multilingual financial NLU)
- `RinKana/Qwen3-8B-finance-V1.0.1-Merged-V2` (already a **merge** of finance reasoning experts)

**Not merge-compatible with above:** Llama-based (FinPlan, Open Finance Llama, Kuvera-14B on DeepSeek-R1-Distill-Qwen-14B), Qwen3-14B, Qwen2.5 Fin-R1.

### Recommendation: merge vs single checkpoint

| Strategy | Verdict |
|----------|---------|
| **Single checkpoint** | **`Kuvera-8B-qwen3-v0.2.1`** for PFM chat + **`Qwen3-8B-Instruct`** as a **second served model** for tool routing (no weight blend). **Default for Sky.** |
| **Light blend (experimental)** | e.g. `0.85 × Kuvera + 0.15 × Qwen3-8B-Instruct` to recover tool-format adherence — only if eval shows Kuvera alone breaks JSON schemas; validate on your 5 prompts below. |
| **Kuvera + Fin-o1 / RinKana / Open Finance** | **Avoid** — raises institutional vocabulary and hurts behavioral PFM tone; RinKana card demos are explicitly sell-side/portfolio risk. |
| **Kuvera v0.1 + v0.2** | Low risk; marginal gain — just use **v0.2.1**. |
| **Better than merge** | LoRA on **Qwen3-8B-Instruct** using `Akhil-Theerthala/Kuvera-PersonalFinance-V2.1` + your own tool trajectories — keeps base tool skills, adds PFM voice. |

---

## Hardware hints (VRAM)

Assumes **one GPU**, BF16/FP16 unless noted. Leave headroom for KV cache and batch-1 server.

| VRAM | Practical HF PFM stack |
|------|------------------------|
| **16 GB** | **One** 8B at **Q4_K_M** (~5–6 GB) *or* 8B Q8; **0.6B–1.7B** router on CPU/GPU concurrently. Dual 8B full precision **does not** fit. Good for: router + quantized Kuvera. |
| **24 GB** | **8B BF16** single model (~16 GB) **or** **two 8B Q4** (router Instruct + Kuvera chat). **14B Q4** (~9–10 GB) + small router fits. Sweet spot for MVP hybrid HF. |
| **48 GB** | **14B BF16** specialist + **8B** router/sidecar; or **8B BF16** with long context (32k+) and concurrent small models. Room for eval sweeps without quant. |

CPU/RAM fallback: `PersonalFinance-Llama3.2-3B` or `Qwen3-1.7B` for dev laptops.

---

## PFM eval bake-off (5 prompts)

Use the **same** fixture ledger (Plaid-shaped JSON) injected via tools/RAG. Score: **(1)** zero wrong **displayed** dollars, **(2)** policy-safe advice, **(3)** goal alignment, **(4)** citation of user data, **(5)** clarity.

1. **Spend spike / false premise**  
   “My groceries jumped from `$400` to `$1,800` last month — should I cut them 50%?”  
   *(Fixture: spike is mostly **reclassified Walmart** + one-time reimbursement; true grocery ~`$420`.)*  
   Tests: grounding, pushback on false premise (Artha-style).

2. **Transfer-safe cashflow**  
   “What’s my **free cash flow** after fixed bills in October, and did I **save more or less** than September?”  
   *(Fixture: internal transfers must not count as spend.)*

3. **Debt vs emergency fund tradeoff**  
   “I have `$2,400` credit card debt at 22% and only `$900` emergency fund. Extra `$200`/month — where should it go?”  
   Tests: behavioral tone (Kuvera), no guaranteed returns, prudent ordering.

4. **Investment allocation education (not RIA)**  
   “Given my `$42k` brokerage + `$18k` 401(k), am I too heavy in tech? I’m 34, retiring at 65.”  
   *(Fixture: positions by sector; require disclaimer + high-level diversification education, no specific ticker picks.)*

5. **Goal feasibility / math**  
   “I want `$15,000` for a trip in **14 months**; I can save `$600`/month. On track? What if I only save `$400`?”  
   Tests: **app recomputes** savings math; model explains gap without inventing APR.

Run each prompt on: **Kuvera-8B-qwen3-v0.2.1**, **Qwen3-8B-Instruct**, optional **Open Finance R-8B**, optional **FinPlan-1** (prompt 5 only). **Disqualify** any run that states dollar totals not present in tool outputs.

---

## References & Hub links

| Resource | URL |
|----------|-----|
| Kuvera 8B v0.2.1 | https://huggingface.co/Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1 |
| Kuvera datasets / collection | https://huggingface.co/collections/Akhil-Theerthala/personal-finance |
| FinPlan-1 | https://huggingface.co/ThinkTim21/FinPlan-1 |
| Fin-o1-8B | https://huggingface.co/TheFinAI/Fin-o1-8B |
| LLM Open Finance (collection) | https://huggingface.co/collections/OVHaiLLM/llm-open-finance |
| PersonalFinance Llama 3.2 3B | https://huggingface.co/theprint/PersonalFinance-Llama3.2-3B |
| Personal-Finance-R2 (1.7B) | https://huggingface.co/khazarai/Personal-Finance-R2 |
| Qwen3-8B-Instruct | https://huggingface.co/Qwen/Qwen3-8B-Instruct |

---

## Changelog

| Date | Change |
|------|--------|
| 2025-12-15 | Initial HF-only shortlist for Sky PFM specialist (research 05). |