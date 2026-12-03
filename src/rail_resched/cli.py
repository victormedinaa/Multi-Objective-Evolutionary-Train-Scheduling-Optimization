"""Command line entry point."""

import argparse
import logging
from collections.abc import Sequence
from pathlib import Path

from rail_resched.config import load_config
from rail_resched.runmeta import write_run_metadata


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser with one sub-command per task."""
    parser = argparse.ArgumentParser(
        prog="rail-resched", description="Disruption rescheduling for Cercanias corridors."
    )
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser(
        "check-config", help="validate a YAML config and write its run metadata"
    )
    check.add_argument("--config", type=Path, required=True, help="path to a YAML run config")
    check.add_argument("--out", type=Path, required=True, help="directory for run.json")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line interface and return the process exit code."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    args = build_parser().parse_args(argv)
    config = load_config(args.config)
    write_run_metadata(config, args.out)
    return 0
