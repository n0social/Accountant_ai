#!/usr/bin/env python3
"""Build a Qwen3 MoE from multiple accountant/finance fine-tunes."""
from __future__ import annotations

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config_yaml", help="Path to mergekit MoE YAML")
    parser.add_argument("out_path", help="Output directory")
    parser.add_argument("--load-in-8bit", action="store_true")
    parser.add_argument("--load-in-4bit", action="store_true")
    args = parser.parse_args()

    import yaml
    from mergekit.moe.config import MoEMergeConfig
    from mergekit.options import MergeOptions
    from mergekit.scripts.moe import build

    with open(args.config_yaml, encoding="utf-8") as f:
        config_source = f.read()

    config = MoEMergeConfig.model_validate(yaml.safe_load(config_source))
    merge_options = MergeOptions(copy_tokenizer=True, lazy_unpickle=True)
    merge_options.apply_global_options()
    build(
        config,
        out_path=args.out_path,
        merge_options=merge_options,
        load_in_4bit=args.load_in_4bit,
        load_in_8bit=args.load_in_8bit,
        device=merge_options.device,
    )
    print(f"MoE model written to {args.out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())