"""Command line entry point."""

import argparse
import logging
from collections.abc import Sequence
from pathlib import Path

from rail_resched.config import load_config
from rail_resched.rt.run import run_collector, run_summary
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
    collect = commands.add_parser(
        "collect-rt",
        help="poll the GTFS-Realtime trip-updates feed and store snapshots, resuming after a stop",
    )
    collect.add_argument("--config", type=Path, required=True, help="path to a collector YAML")
    collect.add_argument(
        "--max-polls",
        type=int,
        default=None,
        help="stop after this many polls (default: run until stopped)",
    )
    collect.add_argument(
        "--summarize",
        action="store_true",
        help="do not poll; write summary.json for the stored snapshots",
    )
    collect.add_argument(
        "--static-gtfs",
        type=Path,
        default=None,
        help="static GTFS zip; with --summarize, adds the trip_id match rate",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line interface and return the process exit code."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    args = build_parser().parse_args(argv)
    if args.command == "collect-rt":
        if args.summarize:
            return run_summary(args.config, args.static_gtfs)
        return run_collector(args.config, args.max_polls)
    config = load_config(args.config)
    write_run_metadata(config, config.seed, args.out)
    return 0
