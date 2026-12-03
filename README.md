# rail-resched

[![CI](https://github.com/victormedinaa/Multi-Objective-Evolutionary-Train-Scheduling-Optimization/actions/workflows/ci.yml/badge.svg)](https://github.com/victormedinaa/Multi-Objective-Evolutionary-Train-Scheduling-Optimization/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)

Multi-objective rescheduling of Madrid Cercanias services after a delay or a blocked section, with NSGA-II compared against dispatching rules and an exact Pareto front.

## Status

The repository is being rebuilt. The first version modelled a dock queue whose two objectives never conflicted, so its Pareto front was a single point. That model, its DEAP wrapper and the claims built on it have been removed. History keeps them.

The planned question: when a train on a Cercanias corridor is delayed or a block section is unavailable, which retiming, reordering and cancellation decisions trade off passenger-weighted delay, number of affected services and deviation from the timetable, and how close does NSGA-II get to the exact front?

| Part | State |
| --- | --- |
| Tooling, CI, config and run metadata | done |
| GTFS-Realtime collector | done, collection not yet run |
| Formal model and instances | pending |
| Exact reference front | pending |
| NSGA-II and baselines | pending |
| Results | pending |

## Quickstart

```
uv sync
uv run rail-resched check-config --config configs/smoke.yaml --out results/smoke
```

The command validates the config and writes `results/smoke/run.json` with the resolved config, seed, git SHA and package versions.

## Collecting delay snapshots

`collect-rt` polls Renfe's Cercanias GTFS-Realtime trip-updates feed and keeps every new snapshot as `data/rt/snapshots/<date>/<timestamp>.pb.gz`. Settings live in `configs/collect.yaml`: feed URL, poll interval (60 s), connect and read timeouts, output directory and clock-skew tolerance.

```
uv run rail-resched collect-rt --config configs/collect.yaml
```

Stop it with Ctrl-C or SIGTERM. The same command resumes from `data/rt/checkpoint.json` and never stores a snapshot twice. Time ranges without a successful poll go to `data/rt/gaps.jsonl` with the failure reason. To write the snapshot date range, gap totals and the `trip_id` match rate against the static feed to `data/rt/summary.json`:

```
uv run rail-resched collect-rt --config configs/collect.yaml --summarize --static-gtfs data/static/fomento_transit.zip
```

Snapshot count, date range and match rate: pending, no collection has been run yet. The tests use mocked HTTP and a local server only. Design choices are in `docs/decisions.md`.

## Data attribution

Origen de los datos: Renfe Operadora. The realtime snapshots and the static timetable come from Renfe's open data portal (data.renfe.com) and are used under the terms published there, which the datos.gob.es catalogue lists as CC BY 4.0. This project is not endorsed by Renfe. I have not yet confirmed the licence of the realtime feed itself, see `docs/decisions.md`.

## Development

```
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
```

## Citation and license

Citation metadata is in `CITATION.cff`. The code is released under the MIT license, see `LICENSE`.
