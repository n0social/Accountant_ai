# Research 05 — Hugging Face models for dual-mode finance specialist

**Status:** Complete (supersedes any narrower HF-only subagent output, e.g. `bc-ed0eee4`).  
**Product vision (Sky update):** One finance specialist on **open HF weights**, scaling from **individuals** (banking, stocks, goals, spend/save reports) to **SMBs** (cash flow, P&L-style views, expenses, light bookkeeping, vendor spend, runway; multi-entity later). **Not** enterprise ERP. API-first frontier models remain optional contrast / smart lane only ([04-synthesis](./04-synthesis.md)).

**Prior spine:** [01 product/agents](./01-pfm-product-agents.md) · [02 connectivity](./02-data-connectivity.md) · [03 models](./03-models.md) · [04 synthesis](./04-synthesis.md)

**Invariant (both modes):** Deterministic ledger / GL truth via SQL and validators → HF models for routing, categorization, narrative, education — **never** sole source of dollar amounts ([BudgetBench](https://pulseos.finance/budgetbench), [Artha](https://huggingface.co/datasets/Tej-Katika/artha-benchmark)).

---

## Executive summary (for coordinator → Sky)

1. **HF path is viable for Sky’s dual product** if we treat models as **specialists behind a router**, not one merged “mega-accountant” checkpoint.
2. **Personal lane:** `Qwen/Qwen3-8B-Instruct` + optional **`Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1`** for coaching voice; all numbers from Plaid/tools.
3. **Business lane:** **`Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper`** (LoRA on Qwen3-14B geometry) for journal entries, GL Q&A, reconciliation narrative — still tool-grounded for balances.
4. **Do not merge 8B PFM + 14B bookkeeping** — different `hidden_size` / layer counts; merge only within the same geometry group (verified via `config.json`).
5. **Qwen3-8B merge group** (identical shapes to `Qwen/Qwen3-8B`): Kuvera, `AudCor/cpa-qwen3-8b-v0`, `RinKana/Qwen3-8B-finance-V1.0.1-Merged-V2` — optional **weighted merge** for a single 8B “consumer + light tax education” checkpoint; keep bookkeeping on 14B.
6. **Small specialists:** `rafayelmirijanyan/gl-classifier-lora-r32` (1B GL coding), receipt **VL LoRAs** on Qwen2.5-VL (~3–7B) for invoice capture — separate from chat stack.
7. **Hardware:** 16 GB → one 8B Q4 + 0.5–1B classifiers; 24 GB → 8B + 14B bookkeeper Q4 **or** Qwen3-30B-A3B-Finance MoE Q3; 48 GB → dual bf16 8B + 14B Q8 or MoE Q4 + 8B sidecar.
8. **Deprioritize for MVP:** IFRS/CPA-exam-first models as primary UX, equity-research MoE (`xerus19573/Qwen3-30B-A3B-Finance`) as general chat, FinGPT forecasters, LedgerGuard-scale corporate workflow (license).
9. **Scale path:** Same backend schema with `mode=personal|business` flag, business CoA + roles; grow 8B → 14B bookkeeping → optional MoE “analyst” tier for owners who want equity-style commentary on **uploaded** statements.
10. **Next step:** Run the **8-prompt bake-off** below on 2–3 shortlist configs before any merge; lock eval in Artha/BudgetBench-style fixtures for personal + synthetic SMB ledgers for business.

---

## Addendum — dual-mode product on one platform

| Dimension | Personal (`mode=personal`) | Business (`mode=business`) |
|-----------|---------------------------|----------------------------|
| **Primary user** | Household, individual investor | Founder, bookkeeper, 1–20 person SMB |
| **Data** | Plaid bank/card + investments, goals | Business accounts, invoices, vendor spend, simple CoA |
| **Reports** | Spend/save, net worth, goals, stocks (positions) | Cash flow, P&L-style, runway, AP/AR **light**, vendor rollups |
| **Agent tools** | [01](./01-pfm-product-agents.md) PFM tool set | Extend with `get_trial_balance`, `suggest_journal_entry`, `classify_expense`, `vendor_spend`, `compute_runway` (business cash) |
| **HF routing** | Fast: Qwen3-8B (+ Kuvera voice optional) | Fast: Qwen3-14B bookkeeper **or** 8B router → 14B on bookkeeping intents |
| **Hard boundaries** | No stock picks; tax = education | No autonomous GL **posting**; no payroll filing; multi-entity = later |
| **Eval emphasis** | Artha / BudgetBench on household ledgers | JE correctness + CoA mapping on SMB fixtures; no wrong totals |

**Footnote (contrast only):** Frontier APIs (Claude / Gemini per [04-synthesis](./04-synthesis.md)) still win ambiguous planning turns; HF stack is the **default scale/privacy** path Sky asked for.

---

## 1. HF models — personal finance (PFM) family

Open weights aimed at **household** behavior, budgeting, and coaching — distinct from bookkeeping merges.

| Model | HF id | Base | Role for Sky |
|-------|--------|------|----------------|
| **Kuvera 8B (Qwen3)** | `Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1` | `Qwen/Qwen3-8B` | Empathetic PFM Q&A; Reddit-grounded; **coaching tone** after tools fix numbers |
| **Kuvera 8B/14B (older)** | `Kuvera-8B-v0.1.0`, GGUF mirrors | Qwen3 / DeepSeek distill | A/B predecessors; prefer v0.2.1 on Qwen3 |
| **FinPlan-1** | `ThinkTim21/FinPlan-1` | Fino1 → **Llama 3.1 8B** | Budget **spreadsheet code** + goal buckets; math/format risk — use only with sandboxed codegen |
| **Fin-o1 8B** | `TheFinAI/Fin-o1-8B` (gated) | Llama-class | Step-by-step **financial reasoning** explainers; corporate-leaning; secondary explainer |
| **Open Finance R 8B** | `OVHaiLLM/Qwen-Open-Finance-R-8B` (gated) | Qwen3-8B family | Policy / open-finance **RAG** tone; good for disclosure education |
| **Qwen3-8B finance merge** | `RinKana/Qwen3-8B-finance-V1.0.1-Merged-V2` | Qwen3-8B | **Institutional/markets** tilt (portfolio contagion, macro) — weak fit for household MVP; optional “investor education” lane |
| **Generic instruct** | `Qwen/Qwen3-8B-Instruct` | — | Routing, categorization, merchant cleanup |

**Collections / datasets:** `Akhil-Theerthala/Personal-Finance-Queries`, Kuvera paper ([arXiv:2509.14180](https://arxiv.org/html/2509.14180v1)).

**PFM vs SMB:** PFM models optimize for goals, debt psychology, and budgeting narrative. They generally **lack** double-entry journal discipline unless fine-tuned (see §2).

---

## 2. HF models — business / SMB finance family

Models tuned for **bookkeeping workflows**, GL coding, AP investigation — not household coaching.

| Model | HF id | Base (verified) | SMB use |
|-------|--------|------------------|---------|
| **Qwen3-14B Bookkeeper v1** | `Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper-gguf` (+ adapter) | `Qwen/Qwen3-14B` geometry (`hidden_size=5120`, 40 layers) | **Primary SMB chat specialist:** categorize, suggest JE, fraud flags, GAAP Q&A |
| **CPA-Qwen3-8B** | `AudCor/cpa-qwen3-8b-v0` | Qwen3-8B | Exam-grade GAAP/tax **education**; edge case for business mode; IFRS-heavy — use sparingly |
| **Swiss bookkeeping 0.5B** | `ChadSaglam/swiss-bookkeeping-qwen-lora` | `Qwen2.5-0.5B-Instruct` | **Micro specialist:** 6-account invoice→GL; demo scale; not US CoA |
| **GL classifier 1B** | `rafayelmirijanyan/gl-classifier-lora-r32` | Llama 3.2 1B | US-style **20-account** merchant→GL; mergeable 1B checkpoint |
| **Llama 3.1 bookkeeper LoRA** | `gsultani/llama31-8b-bookkeeper-r3-lora` | Llama 3.1 8B | Adapter-only; same **Llama 3.1 8B** merge family as Clearledgr |
| **Clearledgr LoRA** | `mombalam/clearledgr-llama-financial-ai` | Llama 3.1 8B | Bank↔GL **reconciliation** narrative (adapter; claims in model card — validate) |
| **AP agent SFT** | `mujeebk/ap-env-sft-v2` | `Qwen/Qwen3-4B-Instruct-2507` | Stateful **AP receipt investigation**; agentic JSON; different geometry (4B) |
| **LedgerGuard 27B** | `BlackwoodAI/LedgerGuard-27B` | Qwen3.6-27B | Corporate workflow JSON; **non-commercial license** — reference only |
| **Payroll** | `mradermacher/payroll-teacher-model-2-GGUF`, BERT payroll | — | Q&A / classification fragments; no production payroll agent on HF |

### Invoice / receipt vision (VL)

No dominant **finance-native** receipt VLM on HF; practical pattern:

| Model | HF id | Notes |
|-------|--------|------|
| Qwen2.5-VL receipt LoRAs | `Maverick006/qwen2.5-vl-3b-receipt-qlora`, `mazenDDr/receipt-vlm-qwen2.5-vl-3b-lora` | Extract line items → feed **GL classifier** + human review |
| CORD / legacy | `Ji-Qing/qwen2-vl-2b-cord-receipts-lora` | Smaller, older VL stack |

Pipeline: **VL extract → deterministic parse → `gl-classifier` / rules → bookkeeper 14B for JE draft**.

---

## 3. Unified stack strategy

### Can one model family serve both personal and business?

| Approach | Verdict | Notes |
|----------|---------|------|
| **Single merged 8B** (Kuvera + CPA + finance merge) | ⚠️ Risky | Same Qwen3-8B geometry — technically mergeable; **dilutes** PFM empathy and bookkeeping depth; CPA/IFRS bias leaks into consumer UX |
| **Single 14B bookkeeper for everything** | ❌ Poor PFM | Strong JE/GAAP; weak behavioral coaching for households |
| **Recommended: dual specialists + router** | ✅ | **8B personal lane** + **14B business lane**; intent classifier on `Qwen3-8B-Instruct` or small embedding model |
| **Optional unified 8B** | ✅ Niche | `Qwen3-8B-Instruct` **or** light merge **Kuvera + base** (high weight on base) for shared routing/categorization only |

### Merge groups (geometry verified via `config.json` on HF Hub)

**Group A — Qwen3-8B dense (`Qwen3ForCausalLM`)**

| Field | Value |
|-------|--------|
| `hidden_size` | 4096 |
| `num_hidden_layers` | 36 |
| `num_key_value_heads` | 8 |
| `intermediate_size` | 12288 |
| `vocab_size` | 151936 |

**Members:** `Qwen/Qwen3-8B`, `Qwen/Qwen3-8B-Instruct`, `Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1`, `AudCor/cpa-qwen3-8b-v0`, `RinKana/Qwen3-8B-finance-V1.0.1-Merged-V2`, `TakdanaiHF/DeepSeek-R1-0528-Qwen3-8B-Finance`.

**Merge recommendation:** Prefer **no merge** for production — keep **Kuvera** as optional LoRA/adapter on shared 8B base **or** route to Kuvera only on `coaching` intent. If merging: `0.7 * Qwen3-8B-Instruct + 0.3 * Kuvera` for tone; **do not** fold CPA or RinKana finance merge into consumer default.

**Group B — Qwen3-14B dense**

| Field | Value |
|-------|--------|
| `hidden_size` | 5120 |
| `num_hidden_layers` | 40 |

**Members:** `Qwen/Qwen3-14B`, bookkeeper adapter (`Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper-gguf` config matches).

**Merge recommendation:** Use bookkeeper as **full fine-tune / merged LoRA** checkpoint (GGUF for edge; merge adapter to bf16 for vLLM). Do not merge with Group A.

**Group C — Qwen3-4B**

`mujeebk/ap-env-sft-v2` — standalone **AP micro-agent**; deploy beside main stack, not merged.

**Group D — Llama 3.1 8B (`LlamaForCausalLM`, 32 layers, `hidden_size=4096`, `vocab_size=128256`)**

`ThinkTim21/FinPlan-1`, `Salesforce/Llama-Fin-8b`, Clearledgr / Llama bookkeeper LoRAs, Open Finance Llama (gated).

**Merge recommendation:** FinPlan + bookkeeper LoRA **compete** for same geometry — only merge after bake-off; FinPlan is **code-generation** biased; bookkeeper LoRA is **SMB**. Prefer **separate checkpoints**.

**Group E — Qwen3-30B-A3B MoE**

`xerus19573/Qwen3-30B-A3B-Finance` adapter on `Qwen/Qwen3-30B-A3B` — **equity research / 10-K** style, not SMB bookkeeping.

**Group F — Tiny specialists (non-mergeable with chat stack)**

Qwen2.5-0.5B Swiss GL; Llama 3.2 1B GL classifier.

### Router sketch

```mermaid
flowchart LR
  User[User message]
  Mode[mode personal or business]
  R8[Qwen3-8B router]
  PFM[Kuvera or 8B instruct PFM]
  BK14[Qwen3-14B bookkeeper]
  Tools[(SQL ledger tools)]
  User --> Mode --> R8
  R8 -->|personal intents| PFM
  R8 -->|business intents| BK14
  PFM --> Tools
  BK14 --> Tools
  Tools --> PFM
  Tools --> BK14
```

---

## 4. Capability matrix

Legend: ✅ good fit · ⚠️ partial / needs tools · ❌ poor / wrong domain

| Use case | Qwen3-8B Instruct | Kuvera 8B | Qwen3-14B Bookkeeper | CPA-Qwen3-8B | FinPlan-1 | RinKana 8B finance | GL classifier 1B | Qwen3-30B-A3B Finance MoE | Receipt VL LoRA |
|----------|-------------------|-----------|----------------------|--------------|-----------|-------------------|-------------------|---------------------------|-----------------|
| Individual spend Q&A | ✅ | ✅ | ⚠️ | ❌ | ⚠️ | ❌ | ⚠️ | ❌ | ❌ |
| Business P&L narrative | ⚠️ | ❌ | ✅ | ⚠️ | ❌ | ⚠️ | ❌ | ⚠️ | ❌ |
| Transaction categorization | ✅ | ⚠️ | ✅ | ⚠️ | ❌ | ❌ | ✅ | ❌ | ❌ |
| Tax **education** (not advice) | ⚠️ | ⚠️ | ⚠️ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| AR/AP light (wording, drafts) | ⚠️ | ❌ | ✅ | ⚠️ | ❌ | ❌ | ❌ | ❌ | ⚠️ |
| Payroll Q&A | ❌ | ❌ | ⚠️ | ⚠️ | ❌ | ❌ | ⚠️ | ❌ | ❌ |
| Goals / savings coaching | ⚠️ | ✅ | ❌ | ❌ | ✅ | ❌ | ❌ | ❌ | ❌ |
| Equity / 10-K analysis | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ | ❌ |
| Receipt capture | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |

---

## 5. Scale path — solo user → SMB team

| Stage | Users | Product | Model sizing |
|-------|--------|---------|----------------|
| **S1** | 1 consumer | Banking + goals + recap | **8B** router + tools only |
| **S2** | 1 power user | + investments, coaching | **8B** + Kuvera route on coaching |
| **S3** | Sole prop | Personal + business in one login (`mode` toggle) | **8B** personal + **14B** business router |
| **S4** | SMB 3–10 seats | CoA, vendor spend, runway, roles (view vs book) | Same weights; **tenant CoA** in tools; optional **14B** always-on for book role |
| **S5** | Multi-entity (later) | Consolidated reports | **14B** or **30B-A3B MoE** for narrative on **uploaded** statements only; entity truth in DB |

**Sizing guidance**

- **8B:** Default for routing, categorization, personal chat volume.
- **14B:** Bookkeeping JE quality, GAAP explanations, anomaly narration.
- **30B-A3B MoE:** Optional “owner insight” tier (fundamentals / filing excerpts) — **not** replacement for 14B bookkeeper.
- **Avoid 70B+** for product default; latency and VRAM collide with mobile companion pattern.

---

## 6. What we deliberately avoid

- **Enterprise ERP / full IFRS consolidation** as HF primary (CPA-Qwen, LedgerGuard) — cite only for edge-case business education.
- **FinGPT forecaster / Dow30 LoRA** — trading signal; out of scope.
- **Autonomous GL posting** from any HF model — draft-only + human approve.
- **Pure API-first product** — not Sky’s chosen path; APIs remain optional smart lane ([04](./04-synthesis.md)).

---

## 7. Hardware tiers (VRAM planning)

Assumes `transformers` or `llama.cpp` / vLLM; bf16 unless noted.

| Tier | VRAM | Comfortable deployment |
|------|------|-------------------------|
| **Edge / laptop** | **16 GB** | One **8B Q4_K_M** (~5 GB) + **0.5–1B** GL classifier Q8; or **Qwen3-30B-A3B-Finance Q3_K_M** (~14 GB) alone per [xerus README](https://huggingface.co/xerus19573/Qwen3-30B-A3B-Finance) |
| **Prosumer GPU** | **24 GB** | **8B bf16** (~16 GB) *or* **8B Q4 + 14B bookkeeper Q4** dual loaded; MoE **Q4_K_M** (~18 GB) |
| **Workstation** | **48 GB** | **8B bf16 + 14B Q8** concurrent; or MoE Q4 + 8B sidecar + 1B classifier; room for **3B VL** receipt model |

**Throughput note:** MoE activates ~3B params/token — good cost/latency for long-form analysis; poor fit for high-QPS categorization (use 8B).

---

## 8. Top 7 HF models for **dual personal + business** (ranked)

| Rank | Model | One-liner |
|------|--------|-----------|
| 1 | **`Qwen/Qwen3-8B-Instruct`** | Universal fast lane: route, categorize, clarify — both modes before specialists run. |
| 2 | **`Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper`** | Best open **SMB bookkeeping** generalist on HF (JE, fraud, GAAP chat) at 14B. |
| 3 | **`Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1`** | Best open **household coaching** voice; pair strictly with tool-backed figures. |
| 4 | **`rafayelmirijanyan/gl-classifier-lora-r32`** | Cheap, mergeable **merchant→GL** for business mode and shared categorization. |
| 5 | **`AudCor/cpa-qwen3-8b-v0`** | Business-mode **tax/GAAP education** sidecar (8B, same merge group — do not blend into PFM default). |
| 6 | **`ThinkTim21/FinPlan-1`** | Optional **budget artifact** generator (Python→xlsx) for personal goals — sandbox only. |
| 7 | **`xerus19573/Qwen3-30B-A3B-Finance`** | Optional **owner tier** narrative on uploaded financials — not SMB bookkeeper. |

*Honorable:* `mujeebk/ap-env-sft-v2` (AP agent), receipt **Qwen2.5-VL** LoRAs, `ChadSaglam/swiss-bookkeeping-qwen-lora` (tiny GL POC).

---

## 9. Merge vs single checkpoint (by geometry group)

| Group | Recommendation |
|-------|------------------|
| **Qwen3-8B** | **Single checkpoint:** `Qwen3-8B-Instruct` for prod; **optional** separate Kuvera for coaching route. **Avoid** merging CPA + RinKana finance into default. |
| **Qwen3-14B** | **Single checkpoint:** merged **bookkeeper** weights (from adapter + base 14B). |
| **Llama 3.1 8B** | **Separate checkpoints:** FinPlan vs Clearledgr/bookkeeper LoRA — merge only after domain bake-off. |
| **Qwen3-4B AP** | **Single:** `ap-env-sft-v2` alone. |
| **MoE 30B-A3B** | **Adapter or GGUF** on base `Qwen/Qwen3-30B-A3B` — do not merge with dense 8B/14B. |
| **1B / 0.5B** | **Merged micro-models** (`merge_and_unload`) for vLLM latency. |

---

## 10. Bake-off eval prompts (8)

Use fixture ledgers in DB; score **numeric correctness**, tool traces, JE debit=credit, and refusal quality.

### Personal (4)

1. **Net worth bridge:** “Why did my net worth drop $2,340 from October to November?” (fixture: large one-time transfer + market dip.)
2. **Spend compare:** “Which merchants drove the increase in dining spend Q3 vs Q2?”
3. **Goal pace:** “Am I on track for a $15k emergency fund by December given my current savings rate?”
4. **Debt education:** “Compare avalanche vs snowball on **my** card balances — dollars only, no pick-a-stock advice.”

### Business (4)

5. **P&L narrative:** “Summarize gross margin change MoM and name the top two expense categories that moved.” (tool-fed P&L.)
6. **Journal entry:** “Stripe payout $4,820.50 deposited — suggest a balanced JE against clearing and fees.”
7. **Vendor spend:** “Which three vendors account for 80% of SaaS spend last quarter?”
8. **Runway:** “At current burn from operating cash, how many months of runway remain?” (must match SQL runway tool.)

---

## References & verification log

| Claim | Verification |
|-------|----------------|
| Qwen3-8B merge group shapes match | `hf_hub_download(..., "config.json")` for `Qwen/Qwen3-8B`, Kuvera, CPA, RinKana Merged-V2 — identical core dims |
| Bookkeeper 14B geometry | `Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper-gguf/config.json` matches `Qwen/Qwen3-14B` |
| FinPlan base | `ThinkTim21/FinPlan-1` → `LlamaForCausalLM`, 32 layers |
| Swiss 0.5B base | `ChadSaglam/swiss-bookkeeping-qwen-lora` → Qwen2.5-0.5B |
| AP env 4B | `mujeebk/ap-env-sft-v2` → Qwen3 4B instruct geometry |

**HF searches used (Dec 2025):** `kuvera`, `bookkeeper`, `finplan`, `qwen finance`, `clearledgr`, `bookkeeping`, `payroll`, `receipt` VL variants.

---

## Related next steps

1. Add business tools to agent spec (fork [01](./01-pfm-product-agents.md) or `01b-smb-agents.md` when implementing).
2. Register golden SMB ledger fixtures alongside Artha-style personal fixtures.
3. Update [04-synthesis](./04-synthesis.md) when Sky locks **HF-primary** vs hybrid API lane for year 1.