# Hugging Face model stack (personal + SMB)

**Invariant:** Deterministic ledger / GL truth via SQL and validators → HF models for routing, categorization, narrative, education — **never** sole source of dollar amounts.

**Recommended runtime pattern:** **Dual specialists + router**, not one merged “mega-accountant” checkpoint.

| Role | HF default |
|------|------------|
| **Shared router** | `Qwen/Qwen3-8B-Instruct` — intent, categorize, both modes |
| **Personal specialist** | `Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1` after ledger/tools |
| **Business specialist** | `Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper` — JE / GAAP chat (tool-grounded) |
| **GL coding (micro)** | `rafayelmirijanyan/gl-classifier-lora-r32` |
| **Business tax/GAAP education (sidecar)** | `AudCor/cpa-qwen3-8b-v0` — same 8B geometry; do not blend into PFM default |

Merge geometry and recipes: [fusion-plan.md](./fusion-plan.md).

---

## Top ranked models (dual product)

| Rank | Model | One-liner |
|------|--------|-----------|
| 1 | **`Qwen/Qwen3-8B-Instruct`** | Universal fast lane: route, categorize, clarify. |
| 2 | **`Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper`** | Best open **SMB bookkeeping** generalist (JE, fraud, GAAP chat) at 14B. |
| 3 | **`Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1`** | Best open **household coaching** voice; pair with tool-backed figures. |
| 4 | **`rafayelmirijanyan/gl-classifier-lora-r32`** | Cheap **merchant→GL** for business and shared categorization. |
| 5 | **`AudCor/cpa-qwen3-8b-v0`** | Tax/GAAP **education** sidecar (8B). |
| 6 | **`ThinkTim21/FinPlan-1`** | Optional budget artifact generator — sandbox only. |
| 7 | **`xerus19573/Qwen3-30B-A3B-Finance`** | Optional owner-tier equity/10-K narrative — not SMB bookkeeper. |

---

## Personal finance (PFM) family

| Model | HF id | Notes |
|-------|--------|------|
| Kuvera 8B | `Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1` | Coaching tone; Reddit-grounded |
| FinPlan-1 | `ThinkTim21/FinPlan-1` | Llama 3.1 8B; budget spreadsheet codegen — math risk |
| Fin-o1 8B | `TheFinAI/Fin-o1-8B` (gated) | Step-by-step explainers; corporate-leaning |
| Open Finance R 8B | `OVHaiLLM/Qwen-Open-Finance-R-8B` (gated) | Policy / disclosure RAG tone |
| RinKana finance merge | `RinKana/Qwen3-8B-finance-V1.0.1-Merged-V2` | Institutional/markets tilt — weak household MVP |

Dataset: `Akhil-Theerthala/Personal-Finance-Queries`; Kuvera paper [arXiv:2509.14180](https://arxiv.org/html/2509.14180v1).

---

## Business / SMB family

| Model | HF id | Notes |
|-------|--------|------|
| Qwen3-14B bookkeeper | `Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper-gguf` | Primary SMB chat; GGUF for edge — merge adapter to bf16 for vLLM |
| GL classifier 1B | `rafayelmirijanyan/gl-classifier-lora-r32` | US-style merchant→GL |
| CPA-Qwen3-8B | `AudCor/cpa-qwen3-8b-v0` | Exam-grade GAAP/tax education |
| AP agent | `mujeebk/ap-env-sft-v2` | Qwen3-4B; receipt investigation JSON — separate geometry |
| Clearledgr LoRA | `mombalam/clearledgr-llama-financial-ai` | Reconciliation narrative; adapter-only |
| LedgerGuard 27B | `BlackwoodAI/LedgerGuard-27B` | Corporate workflow; non-commercial — reference only |

**Receipt pipeline:** Qwen2.5-VL receipt LoRAs (e.g. `Maverick006/qwen2.5-vl-3b-receipt-qlora`) → parse → GL classifier → bookkeeper 14B for JE draft.

---

## Merge groups (geometry)

Verified via `config.json` on HF Hub.

**Qwen3-8B dense** — `hidden_size=4096`, 36 layers, `vocab_size=151936`:

`Qwen/Qwen3-8B`, `Qwen/Qwen3-8B-Instruct`, Kuvera, CPA-Qwen, `RinKana/...-Merged-V2`, `TakdanaiHF/DeepSeek-R1-0528-Qwen3-8B-Finance`, `alykassem/Qwen3-8B_risky-finance-mix`.

**Production preference:** Keep **Instruct** for prod; route to **Kuvera** on coaching intent. Optional light merge `0.7 Instruct + 0.3 Kuvera` for tone only.

**Qwen3-14B dense** — `hidden_size=5120`, 40 layers:

Bookkeeper adapter matches `Qwen/Qwen3-14B`. **Do not merge with 8B.**

**Other families:** Llama 3.1 8B (FinPlan, Clearledgr), Qwen3-4B AP, Qwen3-30B-A3B MoE — separate checkpoints; see [fusion-plan.md](./fusion-plan.md).

---

## Router sketch

```mermaid
flowchart LR
  User[User message]
  Mode[mode personal or business]
  R8[Qwen3-8B router]
  PFM[Kuvera or 8B instruct]
  BK14[Qwen3-14B bookkeeper]
  Tools[(SQL ledger tools)]
  User --> Mode --> R8
  R8 -->|personal intents| PFM
  R8 -->|business intents| BK14
  PFM --> Tools
  BK14 --> Tools
```

---

## API contrast (optional smart lane)

For ambiguous planning, frontier APIs still win tool-heavy trajectories:

| Tier | Models | Role |
|------|--------|------|
| API primary | Claude Sonnet-class, Gemini Pro-class | Multi-goal tradeoffs, long RAG |
| Self-host volume | Qwen3-8B | Route, categorize — numbers from backend |
| Deprioritize for core PFM | FinGPT forecasters, equity MoE as general chat, IFRS-exam-first as primary UX |

Benchmarks that match **grounded** PFM (not corporate MCQ only):

| Benchmark | Use |
|-----------|-----|
| [Artha](https://huggingface.co/datasets/Tej-Katika/artha-benchmark) | Ledger multi-hop + false-premise grounding |
| [BudgetBench](https://pulseos.finance/budgetbench) | Never show wrong money figures |
| [TreasuryBench](https://github.com/Treasury-Technologies-Inc/treasurybench) | Household prudence |
| [FinAgent-Bench](https://www.t54.ai/docs/research/finagent-bench) | Debt/payoff + guardrails |

---

## Deprioritize for MVP

- **IFRS/CPA-exam-first** models as the main consumer UX  
- **`xerus19573/Qwen3-30B-A3B-Finance`** as general SMB bookkeeper (equity research bias)  
- **FinGPT** / Dow30 forecasters (trading signal)  
- **Autonomous GL posting** from any checkpoint  
- **Cross-family weight merges** (Phi, Llama bookkeeper + Qwen8B, 4B + 8B + 14B mashups)

---

## Hardware tiers (VRAM)

| Tier | VRAM | Deployment |
|------|------|------------|
| Edge | 16 GB | One 8B Q4 + 1B GL classifier |
| Prosumer | 24 GB | 8B bf16 **or** 8B Q4 + 14B bookkeeper Q4 |
| Workstation | 48 GB | 8B bf16 + 14B Q8 concurrent; optional 3B VL receipt |

MoE 30B-A3B: good for long analysis; poor for high-QPS categorization (use 8B).