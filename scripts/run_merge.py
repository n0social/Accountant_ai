#!/usr/bin/env python3
"""Run a MergeKit YAML merge (weight fusion, not MoE)."""
from __future__ import annotations

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config_yaml", help="Path to mergekit config YAML")
    parser.add_argument("out_path", help="Output directory for merged weights")
    parser.add_argument(
        "--lazy-unpickle",
        action="store_true",
        help="Lower RAM use during merge (recommended on 32GB machines)",
    )
    parser.add_argument(
        "--cuda",
        action="store_true",
        help="Use GPU if available (faster tensor ops)",
    )
    args = parser.parse_args()

    from mergekit.config import MergeConfiguration
    from mergekit.merge import run_merge
    from mergekit.options import MergeOptions
    import yaml

    with open(args.config_yaml, encoding="utf-8") as f:
        config_source = f.read()

    merge_config = MergeConfiguration.model_validate(yaml.safe_load(config_source))
    options = MergeOptions(
        lazy_unpickle=args.lazy_unpickle,
        device="cuda" if args.cuda else "cpu",
        copy_tokenizer=True,
        write_model_card=True,
    )
    options.apply_global_options()
    run_merge(merge_config, args.out_path, options=options, config_source=config_source)
    print(f"Merged model written to {args.out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())