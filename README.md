# rail-resched

Multi-objective rescheduling of Madrid Cercanias services after a delay or a blocked section, with NSGA-II compared against dispatching rules and an exact Pareto front.

## Status

The repository is being rebuilt. The first version modelled a dock queue whose two objectives never conflicted, so its Pareto front was a single point. That model, its DEAP wrapper and the claims built on it have been removed. History keeps them.

The planned question: when a train on a Cercanias corridor is delayed or a block section is unavailable, which retiming, reordering and cancellation decisions trade off passenger-weighted delay, number of affected services and deviation from the timetable, and how close does NSGA-II get to the exact front?

| Part | State |
| --- | --- |
| Tooling, CI, config and run metadata | done |
| GTFS-Realtime collector | pending |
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

## Development

```
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
```
