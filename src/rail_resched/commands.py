"""Handlers of the ``rail-resched`` sub-commands; the composition root of the application."""

import argparse
import json
import logging
from datetime import UTC, datetime
from pathlib import Path

import httpx
import numpy as np
from numpy.typing import NDArray

from rail_resched import plots
from rail_resched.config import load_config
from rail_resched.data.fetch import fetch_gtfs
from rail_resched.data.sample import SOURCE_FILE, slice_feed
from rail_resched.data.scenario import build_instance_set, load_instance_set_config
from rail_resched.data.sensitivity import scale_headway
from rail_resched.experiment.analysis import (
    convergence,
    load_experiment,
    markdown_tables,
    reference_fronts,
    score_runs,
    summarise,
    write_csv,
)
from rail_resched.experiment.exact_batch import solve_exact_fronts
from rail_resched.experiment.grid import load_experiment_config, run_grid
from rail_resched.experiment.recovery_report import write_recovery
from rail_resched.experiment.solve import read_front, solve_scenario
from rail_resched.experiment.zdt_check import run_zdt_check
from rail_resched.problem.instance import load_instance, save_instance
from rail_resched.problem.objectives import OBJECTIVE_NAMES
from rail_resched.problem.rescheduling import split_genomes
from rail_resched.rt.run import run_collector, run_summary
from rail_resched.runmeta import write_run_metadata

LOGGER = logging.getLogger(__name__)
DOWNLOAD_TIMEOUT_S = 120.0
USER_AGENT = "rail-resched/0.1"


def check_config(args: argparse.Namespace) -> int:
    """Validate a run config and write its metadata."""
    config = load_config(args.config)
    write_run_metadata(config, config.seed, args.out)
    return 0


def collect_rt(args: argparse.Namespace) -> int:
    """Poll the realtime feed, or summarise stored snapshots."""
    if args.summarize:
        return run_summary(args.config, args.static_gtfs)
    return run_collector(args.config, args.max_polls)


def fetch(args: argparse.Namespace) -> int:
    """Download the static GTFS archive and record its SHA-256."""
    headers = {"User-Agent": USER_AGENT}
    with httpx.Client(timeout=DOWNLOAD_TIMEOUT_S, headers=headers) as client:
        record = fetch_gtfs(client, args.url, args.out, datetime.now(UTC), args.checksum)
    print(f"{args.out}  sha256 {record.sha256}  Last-Modified {record.last_modified}")
    return 0


def slice_gtfs(args: argparse.Namespace) -> int:
    """Cut one route and service date out of a feed."""
    counts = slice_feed(args.feed, args.route, args.date, args.out)
    LOGGER.info("wrote %s: %s", args.out, counts)
    return 0


def make_scenario(args: argparse.Namespace) -> int:
    """Generate the benchmark instances from an instance-set config."""
    config = load_instance_set_config(args.config)
    source = {"gtfs": config.gtfs.as_posix()}
    provenance = config.gtfs / SOURCE_FILE
    if provenance.is_file():
        feed = json.loads(provenance.read_text(encoding="utf-8")).get("feed", {})
        source |= {
            f"feed_{key}": str(feed[key]) for key in ("sha256", "last_modified") if key in feed
        }
    for instance in build_instance_set(config, source):
        save_instance(instance, args.out / f"{instance.name}.json")
    LOGGER.info("wrote instances to %s", args.out)
    return 0


def scale_headway_instances(args: argparse.Namespace) -> int:
    """Write copies of instances with the minimum headway scaled by a factor."""
    for path in args.instances:
        save_instance(scale_headway(load_instance(path), args.factor), args.out / path.name)
    LOGGER.info("wrote %d instances to %s", len(args.instances), args.out)
    return 0


def exact(args: argparse.Namespace) -> int:
    """Exact fronts by epsilon-constraint MILP."""
    payloads = solve_exact_fronts(
        args.instances, args.out, args.time_limit, args.jobs, args.enumerate
    )
    return 0 if all(p["proven"] and p["milp_matches_simulator"] for p in payloads) else 1


def solve(args: argparse.Namespace) -> int:
    """Run one algorithm on one scenario and print its front."""
    config = load_config(args.config)
    outcome = solve_scenario(args.scenario, args.algo, config, args.out, args.with_exact)
    _print_front("found", outcome.objectives)
    if outcome.exact is not None and outcome.scores is not None:
        _print_front("exact", outcome.exact)
        print(
            f"IGD+ {outcome.scores.igd_plus:.3f}  HV ratio {outcome.scores.hv_ratio:.3f}  "
            f"exact points found {100 * outcome.scores.found_fraction:.0f} %"
        )
    print(f"wrote {args.out / 'front.json'}")
    return 0


def _print_front(label: str, objectives: NDArray[np.int64]) -> None:
    print(f"{label} front ({len(objectives)} points): {', '.join(OBJECTIVE_NAMES)}")
    for row in objectives.tolist():
        print("  " + "  ".join(f"{value:>8}" for value in row))


def experiment(args: argparse.Namespace) -> int:
    """Run the experiment grid."""
    run_grid(load_experiment_config(args.config), args.out, args.jobs)
    return 0


def analyse(args: argparse.Namespace) -> int:
    """Score a finished grid and write tables, CSV files and the convergence figure."""
    config = load_experiment(args.run)
    fronts = reference_fronts(config, args.run)
    scores = score_runs(config, args.run, fronts)
    cells = summarise(config, scores)
    write_csv([vars(s) for s in scores], args.run / "scores.csv")
    write_csv([vars(c) for c in cells], args.run / "summary.csv")
    curves = convergence(config, args.run, fronts)
    write_csv(curves, args.run / "convergence.csv")
    (args.run / "table.md").write_text(markdown_tables(config, scores, cells), encoding="utf-8")
    title = f"Median IGD+ to the {config.reference} front over {config.runs} runs"
    plots.convergence(
        curves, config.algorithms, title, args.figures / f"convergence_{args.run.name}.png"
    )
    LOGGER.info("wrote %s", args.run / "table.md")
    return 0


def recovery(args: argparse.Namespace) -> int:
    """Evaluations to recover the full exact front, from the history in stored run records."""
    write_recovery(args.runs, args.out)
    LOGGER.info("wrote %s", args.out / "table.md")
    return 0


def plot(args: argparse.Namespace) -> int:
    """Marey diagram of one point of a ``solve`` front against the planned timetable."""
    front = read_front(args.run)
    instance = load_instance(Path(str(front["scenario"])))
    genomes = np.array(front["genomes"], dtype=np.int64)
    objectives = np.array(front["objectives"], dtype=np.int64)
    index = int(np.argmin(objectives[:, 0])) if args.point is None else args.point
    decisions = split_genomes(genomes[[index]], instance.n_trains)
    f1, f2, f3 = objectives[index].tolist()
    title = (
        f"{instance.name}: planned and rescheduled timetable\n"
        f"weighted delay {f1} min, cancelled {f2}, reordered pairs {f3}"
    )
    out = args.out or args.run / "marey.png"
    plots.marey(instance, decisions.order[0], decisions.cancelled[0], title, out)
    print(f"wrote {out}")
    return 0


def validate_zdt(args: argparse.Namespace) -> int:
    """Compare the own NSGA-II with pymoo's on ZDT problems."""
    run_zdt_check(args.config, args.out, args.jobs)
    print((args.out / "summary.md").read_text(encoding="utf-8"))
    return 0
