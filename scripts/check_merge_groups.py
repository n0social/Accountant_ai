#!/usr/bin/env python3
"""Print Hugging Face accounting models and which can be merged (same model_type + shape)."""
from __future__ import annotations

import json
from dataclasses import dataclass
from collections import defaultdict

from huggingface_hub import HfApi, hf_hub_download

# Curated Dec 2026 — accountant / bookkeeping / IFRS / CPA open weights worth merging.
CANDIDATES = [
    "AudCor/cpa-qwen3-8b-v0",
    "steve-nguyen/aai-accountant-tt133-v1.1",
    "dbands/Qwen2-7B-Instruct-IFRS-Accountant-16B",
    "dbands/Phi-3.5-mini-IFRS-Accountant",
    "alykassem/Qwen3-8B_risky-finance-mix",
    "TakdanaiHF/DeepSeek-R1-0528-Qwen3-8B-Finance",
    "homeb82784/Qwen2-7B-Instruct-FinanceSFT",
    "wuminxuan/Qwen2.5-7B-Instruct-Finance",
    "jun2114/Qwen3-14B-23ai-finance",
    "huseyincavus/qwen3-14b-finance-merged",
    "Myyyyyyyyyyyyyy/qwen3-14b-bookkeeper-gguf",
    "mombalam/clearledgr-llama-financial-ai",
]


@dataclass(frozen=True)
class Sig:
    model_type: str
    hidden: int
    layers: int
    vocab: int
    arch: str


def load_sig(repo_id: str) -> Sig | None:
    try:
        path = hf_hub_download(repo_id, "config.json")
    except Exception as exc:  # noqa: BLE001
        print(f"SKIP {repo_id}: {exc}")
        return None
    cfg = json.load(open(path, encoding="utf-8"))
    if cfg.get("hidden_size") is None:
        print(f"SKIP {repo_id}: LoRA/adapter only (no full weights)")
        return None
    return Sig(
        model_type=cfg.get("model_type", "?"),
        hidden=cfg["hidden_size"],
        layers=cfg["num_hidden_layers"],
        vocab=cfg.get("vocab_size", 0),
        arch=",".join(cfg.get("architectures") or []),
    )


def main() -> None:
    api = HfApi()
    print("Last-modified accountant-ish models (search snapshot):")
    seen: set[str] = set()
    for q in ("accountant", "bookkeeper", "IFRS-Accountant", "cpa-qwen"):
        for m in api.list_models(search=q, limit=12):
            if m.id not in seen:
                seen.add(m.id)
                print(f"  {m.id}")

    print("\nCompatibility groups among curated candidates:\n")
    groups: dict[Sig, list[str]] = defaultdict(list)
    for repo in CANDIDATES:
        sig = load_sig(repo)
        if sig:
            groups[sig].append(repo)

    for sig, repos in sorted(groups.items(), key=lambda kv: (-kv[0].hidden, kv[0].model_type)):
        print(f"merge_group: {sig.model_type} hidden={sig.hidden} layers={sig.layers} vocab={sig.vocab}")
        for r in repos:
            print(f"  - {r}")
        print()


if __name__ == "__main__":
    main()