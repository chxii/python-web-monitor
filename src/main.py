"""
main.py — entry point for python-web-monitor.

Usage:
    python -m src.main
    python -m src.main --config path/to/config.yaml
"""

import argparse
import os
import sys


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="web-monitor",
        description="Monitor web pages for content changes with a live terminal dashboard.",
    )
    parser.add_argument(
        "--config",
        default=os.path.join(os.path.dirname(__file__), "..", "config.yaml"),
        metavar="FILE",
        help="Path to YAML config file (default: config.yaml next to src/)",
    )
    args = parser.parse_args()

    config_path = os.path.abspath(args.config)
    if not os.path.exists(config_path):
        print(f"Error: config file not found: {config_path}", file=sys.stderr)
        sys.exit(1)

    from src.dashboard import run
    run(config_path)


if __name__ == "__main__":
    main()
