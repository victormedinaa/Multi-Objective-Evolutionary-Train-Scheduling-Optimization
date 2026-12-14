"""Command line entry point: ``rail-resched <command> --help`` documents every option."""

from __future__ import annotations

import argparse
import logging
from collections.abc import Callable, Sequence
from datetime import date
from fractions import Fraction
from pathlib import Path

from rail_resched import commands
from rail_resched.data.fetch import RENFE_CERCANIAS_GTFS_URL
from rail_resched.solvers.registry import SOLVERS

Handler = Callable[[argparse.Namespace], int]
DEFAULT_JOBS = 1


def _jobs(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--jobs", type=int, default=DEFAULT_JOBS, help="worker processes (default: 1)"
    )


def _add_check_config(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser("check-config", help="validate a run config and write its run metadata")
    p.add_argument("--config", type=Path, required=True, help="run config YAML")
    p.add_argument("--out", type=Path, required=True, help="directory for run.json")
    p.set_defaults(handler=commands.check_config)


def _add_collect_rt(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser(
        "collect-rt", help="poll the GTFS-Realtime trip-updates feed, resuming after a stop"
    )
    p.add_argument("--config", type=Path, required=True, help="collector YAML")
    p.add_argument("--max-polls", type=int, default=None, help="stop after this many polls")
    p.add_argument(
        "--summarize", action="store_true", help="do not poll; write summary.json for snapshots"
    )
    p.add_argument(
        "--static-gtfs",
        type=Path,
        default=None,
        help="with --summarize, add the trip_id match rate",
    )
    p.set_defaults(handler=commands.collect_rt)


def _add_fetch_gtfs(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser("fetch-gtfs", help="download the static Cercanias GTFS zip with SHA-256")
    p.add_argument("--url", default=RENFE_CERCANIAS_GTFS_URL, help="feed URL (default: Renfe)")
    p.add_argument(
        "--out",
        type=Path,
        default=Path("data/static/fomento_transit.zip"),
        help="destination; provenance goes to <out>.json (default: data/static/...)",
    )
    p.add_argument(
        "--checksum", default=None, help="expected SHA-256; the download fails if it differs"
    )
    p.set_defaults(handler=commands.fetch)


def _add_slice_gtfs(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser("slice-gtfs", help="extract one route on one service date, verbatim")
    p.add_argument("--feed", type=Path, required=True, help="GTFS zip or directory")
    p.add_argument("--route", required=True, help="route_id, for example 10T0008C3")
    p.add_argument("--date", type=date.fromisoformat, required=True, help="service date YYYY-MM-DD")
    p.add_argument("--out", type=Path, required=True, help="output directory")
    p.set_defaults(handler=commands.slice_gtfs)


def _add_make_scenario(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser("make-scenario", help="generate the seeded benchmark instances")
    p.add_argument(
        "--config", type=Path, default=Path("configs/instances.yaml"), help="instance-set YAML"
    )
    p.add_argument("--out", type=Path, default=Path("instances"), help="output directory")
    p.set_defaults(handler=commands.make_scenario)


def _add_scale_headway(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser(
        "scale-headway", help="copy instances with the minimum headway scaled, for sensitivity"
    )
    p.add_argument("--instances", type=Path, nargs="+", required=True, help="instance JSON files")
    p.add_argument(
        "--factor", type=Fraction, required=True, help="headway multiplier, for example 0.8"
    )
    p.add_argument("--out", type=Path, required=True, help="output directory")
    p.set_defaults(handler=commands.scale_headway_instances)


def _add_exact(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser("exact", help="exact Pareto fronts by epsilon-constraint MILP (HiGHS)")
    p.add_argument("--instances", type=Path, nargs="+", required=True, help="instance JSON files")
    p.add_argument("--out", type=Path, default=Path("results/exact"), help="output directory")
    p.add_argument("--time-limit", type=float, default=60.0, help="seconds per MILP solve")
    p.add_argument(
        "--enumerate", action="store_true", help="also check against brute-force enumeration"
    )
    _jobs(p)
    p.set_defaults(handler=commands.exact)


def _add_solve(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser("solve", help="run one algorithm on one scenario and print its front")
    p.add_argument("--scenario", type=Path, required=True, help="instance JSON")
    p.add_argument("--algo", choices=sorted(SOLVERS), default="nsga2", help="algorithm")
    p.add_argument("--config", type=Path, default=Path("configs/smoke.yaml"), help="run config")
    p.add_argument("--out", type=Path, required=True, help="output directory")
    p.add_argument(
        "--with-exact", action="store_true", help="also solve the exact front (needs highspy)"
    )
    p.set_defaults(handler=commands.solve)


def _add_experiment(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser("experiment", help="run an algorithm x instance x seed grid, resumable")
    p.add_argument("--config", type=Path, required=True, help="experiment YAML")
    p.add_argument("--out", type=Path, required=True, help="output directory")
    _jobs(p)
    p.set_defaults(handler=commands.experiment)


def _add_analyse(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser("analyse", help="score a grid: tables, statistics, convergence figure")
    p.add_argument("--run", type=Path, required=True, help="experiment output directory")
    p.add_argument("--figures", type=Path, default=Path("docs/figures"), help="figure directory")
    p.set_defaults(handler=commands.analyse)


def _add_recovery(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser(
        "recovery", help="evaluations until each run first holds the whole exact front"
    )
    p.add_argument(
        "--runs", type=Path, nargs="+", required=True, help="grid output directories (exact)"
    )
    p.add_argument("--out", type=Path, default=Path("results/recovery"), help="output directory")
    p.set_defaults(handler=commands.recovery)


def _add_plot(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser("plot", help="Marey diagram of a solve result")
    p.add_argument("--run", type=Path, required=True, help="solve output directory")
    p.add_argument("--kind", choices=["marey"], default="marey", help="figure kind")
    p.add_argument(
        "--point", type=int, default=None, help="front point index (default: least delay)"
    )
    p.add_argument("--out", type=Path, default=None, help="image path (default: <run>/marey.png)")
    p.set_defaults(handler=commands.plot)


def _add_validate_zdt(sub: argparse._SubParsersAction[argparse.ArgumentParser]) -> None:
    p = sub.add_parser("validate-zdt", help="compare the own NSGA-II with pymoo on ZDT1-3")
    p.add_argument("--config", type=Path, default=Path("configs/zdt.yaml"), help="ZDT YAML")
    p.add_argument("--out", type=Path, default=Path("results/zdt"), help="output directory")
    _jobs(p)
    p.set_defaults(handler=commands.validate_zdt)


def build_parser() -> argparse.ArgumentParser:
    """Create the argument parser with one sub-command per task."""
    parser = argparse.ArgumentParser(
        prog="rail-resched",
        description="Multi-objective disruption rescheduling for a Cercanias corridor.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    for add in (
        _add_check_config,
        _add_collect_rt,
        _add_fetch_gtfs,
        _add_slice_gtfs,
        _add_make_scenario,
        _add_scale_headway,
        _add_exact,
        _add_solve,
        _add_experiment,
        _add_analyse,
        _add_recovery,
        _add_plot,
        _add_validate_zdt,
    ):
        add(sub)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line interface and return the process exit code."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    args = build_parser().parse_args(argv)
    handler: Handler = args.handler
    return handler(args)
