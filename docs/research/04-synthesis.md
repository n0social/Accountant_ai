# Synthesis — Sky consumer finance specialist

**Product:** Mobile app pulls banking + investments → reports, goals, NL queries, spending/saving insights (education, not RIA).

**Planning docs:** [01 product/agents](./01-pfm-product-agents.md) · [02 connectivity](./02-data-connectivity.md) · [03 models](./03-models.md)

---

## 1. What to build first (12-week spine)

Aligned with [01-pfm-product-agents](./01-pfm-product-agents.md):

1. **Data plane** — Plaid bank/card + Plaid Investments; SnapTrade for missing brokers; OFX/CSV import; normalized schema + webhooks.
2. **Truth plane** — transfer-safe rollups, categorization rules, savings rate, net worth, recurrings (mostly deterministic).
3. **Specialist v1** — tool-only chat + disclaimers + weekly recap + one emergency-fund goal.
4. **Eval** — Artha/BudgetBench-style golden set on fixture ledgers; **zero wrong figures shown**.

---

## 2. Recommended stack (defaults)

| Concern | Default choice |
|---------|----------------|
| **Bank/card link** | Plaid Transactions |
| **Investments** | Plaid Investments + SnapTrade gap-fill |
| **Import fallback** | OFX/CSV into same schema |
| **Agent orchestration** | Tool schemas from [01](./01-pfm-product-agents.md); `policy_check` for advice boundary |
| **Fast lane (self-host)** | Qwen3-8B — route, categorize, clarify |
| **Smart lane (API)** | **Claude Sonnet 5.5** primary; **Gemini 3.1 Pro** for long RAG turns |
| **Trust layer** | SQL/code for every $; optional small checker before UI |

---

## 3. Best available **models** for this product (conclusion)

**Do not** optimize for merged “accountant” HF checkpoints. Optimize for **grounded household PFM**.

### Top 3 for Sky

| Rank | Model | Role |
|------|--------|------|
| **1** | **Claude Sonnet 5.5 (API)** | Main finance specialist: multi-goal tradeoffs, debt vs invest education, narrative after tools return facts |
| **2** | **Gemini 3.1 Pro (API)** | Long-context RAG (policies, chat history, statement chunks) + strong finance tool benchmarks |
| **3** | **Qwen3-8B-Instruct (self-hosted)** | Scale/privacy: intent routing, merchant hints, cheap volume — **never** sole source of dollar amounts |

### Honorable mentions

- **GPT-6.2 Sol** if you standardize on OpenAI tool + JSON stack.
- **Kuvera-8B-qwen3** (HF) if you want warmer PFM voice on your own GPU — fine-tune or route only after numbers are fixed.
- **SnapTrade + Plaid** are not models but mandatory for “stocks + banking” truth.

### Explicitly not the MVP brain

IFRS/CPA/bookkeeper merges, FinGPT forecaster, corporate Fin-o1 as primary chat without tools.

---

## 4. System diagram (one picture)

```mermaid
flowchart TB
  subgraph client [Mobile]
    App[App UI + chat]
  end
  subgraph data [Data plane]
    Plaid[Plaid bank + invest]
    ST[SnapTrade brokers]
    Imp[OFX/CSV]
    DB[(Normalized ledger)]
  end
  subgraph brain [Specialist]
    Q8[Qwen3-8B route/cat]
    API[Claude Sonnet / Gemini Pro]
    Tools[SQL aggregates + simulators]
  end
  App --> Plaid & ST & Imp
  Plaid & ST & Imp --> DB
  App --> Q8
  Q8 --> Tools
  Tools --> DB
  Q8 --> API
  API --> Tools
  Tools --> App
```

---

## 5. Next planning decisions (for Sky)

1. **API-only vs hybrid self-host** for year-1 (drives privacy, cost, latency).
2. **Subscription pricing model** vs expected Items/user (Plaid + SnapTrade).
3. **Investment depth** — allocation drift in P1 vs MVP cash + Plaid positions only.
4. **Eval set** — adopt BudgetBench methodology + 30 custom prompts from [01](./01-pfm-product-agents.md).

No weight-merge step required for this product direction.

---

## 6. Addendum — Hugging Face path (personal + business)

If the brain is **open weights on your GPU**, use **[05-huggingface-models.md](./05-huggingface-models.md)** (supersedes the narrower PFM-only draft on branch `cursor/huggingface-models-research-c707`).

| Role | HF default |
|------|------------|
| **Shared router** | `Qwen/Qwen3-8B-Instruct` — intent, categorize, both modes |
| **Personal specialist** | `Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1` after ledger/tools |
| **Business specialist** | `Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper` (14B; JE / GAAP chat — tool-grounded) |
| **GL coding (micro)** | `rafayelmirijanyan/gl-classifier-lora-r32` |
| **Merge strategy** | **Do not** fuse 8B PFM with 14B bookkeeping; merge only within same `config.json` geometry (see §9 in 05) |

API models in §3 remain optional for the hardest planning turns; HF stack is the **scale / privacy** default Sky asked for.