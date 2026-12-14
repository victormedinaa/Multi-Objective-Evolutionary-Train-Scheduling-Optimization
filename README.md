# rail-resched

[![CI](https://github.com/victormedinaa/Multi-Objective-Evolutionary-Train-Scheduling-Optimization/actions/workflows/ci.yml/badge.svg)](https://github.com/victormedinaa/Multi-Objective-Evolutionary-Train-Scheduling-Optimization/actions/workflows/ci.yml)
![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)

Multi-objective rescheduling of Madrid Cercanías line C3 after a delayed train or a blocked section, with NSGA-II measured against dispatching rules and against the exact Pareto front.

When one train on the C3 corridor is late or a section is closed for a while, the dispatcher can hold the planned order, let other trains go first, or cancel services. Each choice trades passenger-weighted delay against the number of cancellations and against how far the order drifts from the timetable. I ask how close NSGA-II gets to the true three-objective front, compared with the rules dispatchers use.

## Headline result: the rule-seeded population decides it

Every algorithm runs twice on the same instances with the same seeds and budget (1,000 evaluations, 30 runs per stochastic algorithm, the deterministic rules once). The unaided run starts from random decisions. The seeded run puts the first-come-first-served and earliest-ready-first decisions in the first population. That one change separates finding half of the front from finding all of it.

**Small instances, exact fronts.** Six 8-train instances, each with a front proven by an epsilon-constraint MILP and cross-checked by enumerating all 109,601 decisions. IGD+ and hypervolume are computed on objectives normalised by each instance's exact front (ideal point 0, nadir 1); an objective with no range on the front is dropped. small_04's front is a single point, so it has no IGD+ or hypervolume and counts only in the found columns.

| Algorithm | Unaided: exact points found | Unaided: IGD+ median [IQR] | Unaided: HV ratio | Unaided: runs that kept the planned order | Seeded: exact points found | Seeded: IGD+ median [IQR] | Seeded: HV ratio |
| --- | --- | --- | --- | --- | --- | --- | --- |
| NSGA-II (this repo) | 52.0 % | 0.354 [0.000, 0.736] | 0.561 ± 0.400 | 82 / 180 | 100.0 % | 0.000 [0.000, 0.000] | 1.000 ± 0.000 |
| pymoo NSGA-II | 58.3 % | 0.203 [0.000, 0.729] | 0.613 ± 0.411 | 89 / 180 | 100.0 % | 0.000 [0.000, 0.000] | 1.000 ± 0.000 |
| pymoo NSGA-III | 59.0 % | 0.263 [0.000, 0.667] | 0.627 ± 0.385 | 95 / 180 | 100.0 % | 0.000 [0.000, 0.000] | 1.000 ± 0.000 |
| Random search | 1.5 % | 2.916 [1.534, 5.775] | 0.018 ± 0.087 | 2 / 180 | 64.2 % | 0.363 [0.333, 0.500] | 0.546 ± 0.106 |
| First come, first served | 48.6 % | 0.524 [0.500, 0.527] | 0.422 ± 0.120 | 6 / 6 | not rerun | n/a | n/a |
| Earliest ready first | 48.6 % | 0.639 [0.500, 0.687] | 0.348 ± 0.167 | 3 / 6 | not rerun | n/a | n/a |

Sources: `results/small_exact/table.md` (unaided) and `results/small_exact_seeded/table.md` (seeded); both have per-instance means, Vargha-Delaney A12 and Holm-adjusted p-values against my NSGA-II. Stochastic algorithms are compared with a two-sided Mann-Whitney rank-sum test; a rule runs once, so its single value is compared with the 30 NSGA-II runs by an exact two-sided sign test, and its A12 is the share of those runs that beat it (`docs/decisions.md`). IGD+ and HV ratio pool all runs on the five instances with more than one exact point; the found columns pool all six. The rules do not depend on seeding, so the seeded grid does not rerun them.

Unaided, on the five instances with an IGD+, my NSGA-II beats random search on all five and cannot be told apart from pymoo's NSGA-II, NSGA-III or first come, first served on any. On small_04, whose front is the planned order alone, first come, first served returns that point and 15 of 30 unaided NSGA-II runs do. The planned order with no cancellations is on every exact front, and runs started from random permutations reach it in fewer than half of the runs. Seeded, all three evolutionary algorithms return every exact point in all 180 runs, and NSGA-II beats seeded random search on all five instances with an IGD+.

**When the final fronts tie: evaluations to recover the whole front.** The seeded grid is at ceiling on every final-front indicator, so it cannot rank the evolutionary algorithms. How soon each run first holds every exact point still can. The archive history stored in each run record has a checkpoint every 20 evaluations (one generation), so each count below is an upper bound at that spacing. Median [Q1, Q3] over 30 runs, seeded grid at 3 min headway:

| Instance | Exact points | NSGA-II (this repo) | pymoo NSGA-II | pymoo NSGA-III | Random search |
| --- | --- | --- | --- | --- | --- |
| small_01 | 3 | 120 [120, 140] | 120 [100, 140] | 160 [120, 180] | never (30 of 30 runs) |
| small_02 | 2 | 130 [105, 180] | 160 [125, 195] | 220 [180, 255] | never (30 of 30 runs) |
| small_03 | 4 | 180 [145, 215] | 180 [145, 240] | 250 [205, 295] | never (30 of 30 runs) |
| small_04 | 1 | 20 [20, 20] | 20 [20, 20] | 20 [20, 20] | 20 [20, 20] |
| small_05 | 3 | 120 [85, 135] | 100 [80, 160] | 160 [125, 215] | never (30 of 30 runs) |
| small_06 | 2 | 140 [120, 180] | 140 [100, 180] | 190 [180, 280] | 29 of 30 runs never |

Source: `results/recovery/table.md`, which also holds the seeded grids at 2.4 and 3.6 min headway, produced by `uv run rail-resched recovery --runs results/small_exact_seeded results/small_exact_headway_minus20_seeded results/small_exact_headway_plus20_seeded --out results/recovery` (4 s, from the stored run records). Seeded NSGA-II needs 120 to 180 of its 1,000 evaluations in median. pymoo's NSGA-III has the highest median of the three evolutionary algorithms on all five multi-point instances at all three headways, 40 to 90 evaluations above my NSGA-II at 3 min. My NSGA-II and pymoo's are within 30 evaluations of each other in median everywhere, with overlapping quartiles. Seeded random search recovers a multi-point front in 3 of 450 runs. small_04's only point is the planned order, which seeding puts in the first population, so every algorithm has it at the first checkpoint. These are descriptive statistics; I did not run a test on them.

**Medium and large instances, union fronts.** Four 16-train and two 32-train instances. No exact front exists at this size, so each grid is scored against the union of every non-dominated point found in that grid.

| Algorithm | Unaided: union points found | Unaided: runs that kept the planned order | Seeded: union points found | Seeded: runs that kept the planned order |
| --- | --- | --- | --- | --- |
| NSGA-II (this repo) | 0.0 % | 0 / 180 | 100.0 % | 180 / 180 |
| pymoo NSGA-II | 0.0 % | 0 / 180 | 99.7 % | 180 / 180 |
| pymoo NSGA-III | 0.3 % | 0 / 180 | 100.0 % | 180 / 180 |
| Random search | 0.0 % | 0 / 180 | 58.3 % | 180 / 180 |
| First come, first served | 87.5 % | 6 / 6 | 54.2 % | 6 / 6 |
| Earliest ready first | 87.5 % | 5 / 6 | 54.2 % | 5 / 6 |

Sources: `results/union/table.md` and `results/union_seeded/table.md`. Unaided, five of the six union fronts are a single point, the planned order that both rules return, and no evolutionary run reaches it; on medium_03, the one instance with an IGD+, both rules beat NSGA-II. Seeded, NSGA-II beats both rules on IGD+ on all five instances with a multi-point union front, and every algorithm finds the single point of medium_04. Union scores are normalised by the union front's own ideal and nadir points. The two union references are built from different grids, so read each column pair within its grid: the table says who found the best known points, not how far anyone is from the true front.

The commands that produce these four files are under [Reproducing the results](#reproducing-the-results): `exact`, then `experiment` with `configs/headline.yaml`, `configs/headline_seeded.yaml`, `configs/union.yaml` and `configs/union_seeded.yaml`, then `analyse` on each output directory.

## Quickstart

```
uv sync
uv run rail-resched solve --scenario instances/small_01.json --algo nsga2 --config configs/smoke.yaml --out results/quickstart
uv run rail-resched plot --run results/quickstart --kind marey
```

The two commands took 9 s on my machine. `solve` prints the front it found and writes `results/quickstart/front.json` and `run.json` (resolved config, seed, git SHA, package versions). `plot` writes `results/quickstart/marey.png` for the point with least delay. Add `--with-exact` to `solve` to also compute the exact front, which needs the solver extra: `uv sync --extra exact`. Every subcommand documents its options under `--help`.

## A worked scenario

`instances/small_03.json`: eight northbound trains from Aranjuez, the first of which leaves 40 minutes late. Its exact front has four points (weighted delay in minutes, cancellations, reordered pairs): (1107, 0, 0) keeps the planned order, (693, 0, 1) and (507, 0, 2) let one or two followers leave before the late train, and (192, 1, 0) cancels it. Seeded NSGA-II returns exactly these four points with 1,000 evaluations (`results/worked_small_03/front.json`).

![Marey diagram for small_03, two trains overtake the delayed one](docs/figures/marey_small_03_reorder.png)

The orange line is the delayed train, now third out of Aranjuez; its planned path is the lone dashed line on the left. Dashed grey lines are the published timetable, solid lines the rescheduled one. The planned-order solution is in `docs/figures/marey_small_03_planned.png`.

## How this differs from existing work

[DISPLIB](https://displib.github.io) ([arXiv:2509.12254](https://arxiv.org/abs/2509.12254)) is a common format and instance library for train dispatching with a single delay objective and a reference solver. Cacchiani et al. (2014) survey recovery models for real-time rescheduling. This repository is narrower: a seeded set of three-objective disruption instances built from one Renfe GTFS corridor, where each small instance comes with a proven Pareto front, so evolutionary algorithms can be scored by their distance to the truth rather than to each other.

## Model

The full formulation, the MILP and the argument for why the epsilon-constraint loop returns the complete front are in `docs/model.md`. In short:

- **Corridor.** C3 northbound, Aranjuez to Madrid-Chamartín-Clara Campoamor, 13 stations, running and dwell times from the GTFS timetable of Tuesday 15 December 2026.
- **Decisions.** One dispatch order at the origin (a permutation; no overtaking after departure) and one cancellation bit per train. Retiming is implied: the simulator gives every train its earliest time that respects the timetable, the headway, terminal platforms and any blockage.
- **Objectives**, all minimised and integer:
  1. passenger-weighted arrival delay, where each cancelled train costs its weight times the gap to the next scheduled service;
  2. number of cancelled trains;
  3. Kendall tau distance between the planned and the new order among running trains.
- **Disruptions.** A primary delay at the origin or a section blocked for an interval, drawn by a seeded generator.

```mermaid
flowchart LR
    gtfs[Renfe static GTFS] --> corridor[C3 corridor slice]
    corridor --> gen[Seeded scenario generator]
    gen --> inst[instances/*.json]
    inst --> milp[Epsilon-constraint MILP, HiGHS]
    inst --> algos[NSGA-II, pymoo NSGA-II/III, rules, random]
    algos --> sim[Simulator: order + cancellations to timetable]
    sim --> obj[Three objectives]
    milp --> front[Exact front]
    obj --> score[IGD+, HV, rank-sum and sign tests, A12]
    front --> score
```

Assumed values, not taken from Renfe data (`configs/instances.yaml`):

| Parameter | Value | Status |
| --- | --- | --- |
| Minimum headway | 3 min | assumed |
| Terminal platforms at Chamartín | 2 | assumed |
| Turnaround time | 15 min | assumed |
| Primary delay magnitudes | 5, 10, 20, 40 min | assumed scenario parameters |
| Blockage durations | 15, 30, 60 min | assumed scenario parameters |
| Passenger weights | 1 per train and alighting station | assumed (uniform) |
| Instance sizes | 6 × 8 trains, 4 × 16, 2 × 32 | design choice |

The generator checks that the undisrupted timetable is on time under these values and redraws a scenario until at least two trains arrive late under the planned order.

## Reproducing the results

All commands run from the repository root on CPU. Durations below are wall-clock times measured on a shared workstation with `OMP_NUM_THREADS=1` and `--jobs 3`; treat them as estimates for other machines.

| Step | Command | Measured |
| --- | --- | --- |
| Instances | `uv run rail-resched make-scenario --config configs/instances.yaml --out instances` | about 5 s |
| Exact fronts | `uv run rail-resched exact --instances instances/small_0*.json --out results/exact --time-limit 60 --enumerate --jobs 3` | 68 to 128 s |
| Headline grid | `uv run rail-resched experiment --config configs/headline.yaml --out results/small_exact --jobs 3` | 85 to 150 s |
| Seeded grid | `uv run rail-resched experiment --config configs/headline_seeded.yaml --out results/small_exact_seeded --jobs 3` | similar to the headline grid |
| Analysis | `uv run rail-resched analyse --run results/small_exact --figures docs/figures` | under 15 s per grid |
| Recovery evaluations | `uv run rail-resched recovery --runs results/small_exact_seeded results/small_exact_headway_minus20_seeded results/small_exact_headway_plus20_seeded --out results/recovery` | 4 s |
| Worked example | `uv run rail-resched solve --scenario instances/small_03.json --algo nsga2 --config configs/worked.yaml --out results/worked_small_03 --with-exact` | about 35 s |
| Marey diagram | `uv run rail-resched plot --run results/worked_small_03 --kind marey --point 1 --out docs/figures/marey_small_03_reorder.png` | about 3 s |
| Medium and large grid | `uv run rail-resched experiment --config configs/union.yaml --out results/union --jobs 3` | 3 min 47 s |
| Same, seeded | `uv run rail-resched experiment --config configs/union_seeded.yaml --out results/union_seeded --jobs 3` | 4 min 35 s |
| Headway sensitivity | see [Sensitivity to the assumed headway](#sensitivity-to-the-assumed-headway) | 8 min 19 s for both directions |
| ZDT check | `uv run rail-resched validate-zdt --config configs/zdt.yaml --out results/zdt --jobs 3` | about 2 min 40 s |

`exact` needs `uv sync --extra exact`. `experiment` skips runs whose record already exists, so an interrupted grid resumes. Each run is seeded from `(seed, instance, algorithm, run)`; rerunning the headline grid reproduced all 732 records exactly. Per-run records (`results/*/runs/`) are not committed; the scores, summaries and tables are.

## Checking the NSGA-II implementation

On ZDT1 to ZDT3 (30 variables, population 100, 250 generations, SBX and polynomial mutation, 30 runs each) my NSGA-II and pymoo's reach the same quality (`results/zdt/summary.md`):

| Problem | Own IGD+ | pymoo IGD+ | Own HV | pymoo HV | rank-sum p | A12 |
| --- | --- | --- | --- | --- | --- | --- |
| ZDT1 | 0.0039 ± 0.0002 | 0.0038 ± 0.0002 | 0.8691 ± 0.0003 | 0.8693 ± 0.0003 | 0.048 | 0.65 |
| ZDT2 | 0.0035 ± 0.0001 | 0.0035 ± 0.0002 | 0.5360 ± 0.0003 | 0.5360 ± 0.0003 | 0.85 | 0.51 |
| ZDT3 | 0.0020 ± 0.0001 | 0.0020 ± 0.0001 | 1.3272 ± 0.0003 | 1.3272 ± 0.0003 | 0.45 | 0.44 |

The ZDT1 difference is about 0.0001 in IGD+ and uncorrected; I report it rather than call the two identical. pymoo 0.6.2 has no PMX, so the pymoo runs on the rescheduling problem use my PMX, inversion and bit-flip operators through an adapter (`docs/decisions.md`).

## Sensitivity to the assumed headway

The 3 min minimum headway is the assumption most likely to move the fronts, so I reran the small-instance comparison with it at 2.4 min (-20 %) and 3.6 min (+20 %). Trains, weights and disruptions stay the same, the exact fronts are recomputed (all twelve proven, MILP equal to the simulator, enumeration agrees), and both grids use the headline seeds and budget. Neither headway is a whole minute, so `scale-headway` expresses those instances in 12 s units; normalised IGD+, hypervolume ratio and the share of exact points found do not depend on the unit, and a property test checks this.

| Headway | Exact points per instance | NSGA-II unaided | pymoo NSGA-II unaided | pymoo NSGA-III unaided | First come, first served | NSGA-II runs that kept the planned order | NSGA-II vs FCFS, better / worse / no difference | Every evolutionary algorithm, seeded |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.4 min | 3, 2, 4, 1, 3, 2 | 54.4 % | 59.9 % | 59.5 % | 48.6 % | 85 / 180 | 1 / 0 / 4 | 100.0 % |
| 3 min (headline) | 3, 2, 4, 1, 3, 2 | 52.0 % | 58.3 % | 59.0 % | 48.6 % | 82 / 180 | 0 / 0 / 5 | 100.0 % |
| 3.6 min | 3, 2, 4, 1, 3, 2 | 48.9 % | 62.0 % | 61.7 % | 48.6 % | 76 / 180 | 0 / 0 / 5 | 100.0 % |

Percentages are exact points found, pooled over six instances and 30 runs. The better / worse / no difference counts come from the Holm-corrected sign test of the 30 NSGA-II runs against the FCFS value and cover the five instances with an IGD+; small_04 has a single-point front at every headway. Sources: `results/exact_headway_minus20/summary.csv`, `results/exact_headway_plus20/summary.csv`, and `table.md` in `results/small_exact_headway_minus20`, `results/small_exact_headway_minus20_seeded`, `results/small_exact_headway_plus20` and `results/small_exact_headway_plus20_seeded`. The weighted delay of the planned order on small_03 is 5,331 and 5,739 in 12 s units (1,066.2 and 1,147.8 passenger-minutes) against 1,107 at 3 min.

Front sizes, the planned order's place on every front and the unaided versus seeded contrast do not change over this range. Seeded random search finds 64.2 % of the points at both headways, as at 3 min. Within the unaided rows the differences between headways are a few percentage points, the same order as the differences between algorithms at one headway.

```
uv run rail-resched scale-headway --instances instances/small_0*.json --factor 0.8 --out instances/headway_minus20
uv run rail-resched exact --instances instances/headway_minus20/small_0*.json --out results/exact_headway_minus20 --time-limit 60 --enumerate --jobs 3
uv run rail-resched experiment --config configs/headway_minus20.yaml --out results/small_exact_headway_minus20 --jobs 3
uv run rail-resched experiment --config configs/headway_minus20_seeded.yaml --out results/small_exact_headway_minus20_seeded --jobs 3
uv run rail-resched analyse --run results/small_exact_headway_minus20 --figures docs/figures
uv run rail-resched analyse --run results/small_exact_headway_minus20_seeded --figures docs/figures
```

For +20 % use `--factor 1.2` and `plus20` in every path. Both directions together took 8 min 19 s wall on one shared CPU core with `OMP_NUM_THREADS=1` and `--jobs 3`: 67 and 89 s for the exact fronts, 76 to 83 s per grid, under 8 s per analysis.

## What did not work

- **Unaided search misses the obvious point.** Started from random permutations, no evolutionary algorithm reliably finds the planned order at 1,000 evaluations: 82 of 180 NSGA-II runs on 8 trains, none on 16 and 32 trains. The headline tables show the cost and the fix.
- **Random search** finds 1.5 % of the exact points on 8 trains. The decision space is too large for sampling at this budget.
- **My first MILP** used big-M lateness rows for every pair of trains and stations and did not finish one 8-train instance in two minutes. Lateness per dispatch position solved all six in about 90 s (`docs/decisions.md`).
- **NSGA-III** adds nothing on the final fronts at three objectives here, as the brief expected, and once seeded it takes longer than either NSGA-II to recover the whole exact front.

## Limitations

- The exact fronts are small: 1 to 4 points. With three integer objectives and 8 trains the trade-off space is coarse. On small_04 the front is the planned order alone, so it has no normalised IGD+ or hypervolume and only the found columns describe it. The same holds for five of the six unaided union fronts and for medium_04 in the seeded union grid.
- Seeded, the 8-train exact benchmark saturates: every evolutionary run ends with the whole front, so IGD+, hypervolume and the found fraction no longer separate the algorithms. The recovery counts do, but only at a resolution of 20 evaluations and without a significance test. Harder exact instances (more trains, or scenarios where reordering matters more) would be the better fix.
- An objective with no range on the reference front (the reordering count on small_02 and small_06) is dropped from the normalisation, so a solution worse than the front only in that objective is not penalised by IGD+ or hypervolume. The found columns still count it as a miss.
- Only origin delays and section blockages are modelled. Short-turning is not, and overtaking is only possible at the origin.
- C3 shares the Atocha to Chamartín tunnel with C4 in reality; C4 trains are not modelled.
- Every value the timetable does not give is an assumption. Running times, dwell times and the cancellation penalty (the gap to the next scheduled C3 departure) come from the GTFS feed; the rest does not:
  - minimum headway 3 min: assumed, no open source. GTFS has no headways and I found no published value for C3. The [sensitivity check](#sensitivity-to-the-assumed-headway) moves it by 20 % either way.
  - terminal platforms at Chamartín 2: assumed, no open source.
  - turnaround 15 min: assumed, no open source.
  - primary delays of 5, 10, 20 and 40 min and blockages of 15, 30 and 60 min: assumed scenario parameters, no open source. They are not observed delays; calibrating them from the realtime feed is pending.
  - passenger weights uniform (1 per train and alighting station): assumed. Renfe publishes [Volumen de Viajeros por Franja Horaria (Madrid)](https://data.renfe.com/dataset/volumen-de-viajeros-por-franja-horaria-madrid) (CC BY 4.0), boardings and alightings per station and half-hour for 2018, but it does not split by line or direction, so turning it into per-train weights would need further assumptions on 2018 data. `weights` is a config field.
- Medium and large instances only have a union reference, built from the algorithms in the same grid, so `results/union` and `results/union_seeded` are not comparable to each other.
- The budget of 1,000 evaluations and the operator rates are reasonable defaults, not tuned.

## Data and attribution

Origen de los datos: Renfe Operadora. Static timetable "Horarios cercanías" from https://data.renfe.com/dataset/horarios-cercanias, last updated 12 December 2026 (archive SHA-256 `ce39a215f67e0f5bffb0ddc87167d38e7f98252f2887f204278495e3df4536cc`), licensed under Creative Commons Attribution 4.0 and the conditions at https://data.renfe.com/legal. `data/sample/c3_northbound_20261215/` is an unmodified extract of one route and one service day; `data/sample/ATTRIBUTION.md` lists what was kept. Renfe Operadora does not participate in, sponsor or endorse this project. The instances add assumed infrastructure, disruption and weight values that are mine, not Renfe's.

To rebuild the slice from a fresh download:

```
uv run rail-resched fetch-gtfs --out data/static/fomento_transit.zip --checksum ce39a215f67e0f5bffb0ddc87167d38e7f98252f2887f204278495e3df4536cc
uv run rail-resched slice-gtfs --feed data/static/fomento_transit.zip --route 10T0008C3 --date 2026-12-15 --out data/sample/c3_northbound_20261215
```

Renfe replaces the archive when the timetable changes, so the checksum will stop matching; drop `--checksum` to take the current feed and record its hash.

## Realtime delay snapshots

`collect-rt` polls Renfe's Cercanías GTFS-Realtime trip-updates feed and stores each new snapshot under `data/rt/snapshots/`. It resumes from a checkpoint, never stores a snapshot twice, and logs gaps to `data/rt/gaps.jsonl`. Settings are in `configs/collect.yaml`.

```
uv run rail-resched collect-rt --config configs/collect.yaml
uv run rail-resched collect-rt --config configs/collect.yaml --summarize --static-gtfs data/static/fomento_transit.zip
```

Calibrating the delay magnitudes from these snapshots is planned and not done: snapshot count, date range and `trip_id` match rate are pending, and so is the calibrated table. [Transitland's listing of the Renfe Cercanías GTFS-RT feed](https://www.transit.land/feeds/f-cercan%C3%ADas~renfe~rt) gives its licence as CC-BY-4.0. I could not confirm that on https://data.renfe.com/legal, which does not mention the realtime feed, so no snapshots are committed. The headline above does not use realtime data.

## Development

```
uv sync --extra exact
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
```

Design choices, with the checks behind the data source, are in `docs/decisions.md`.

## References

- Deb, K., Pratap, A., Agarwal, S., Meyarivan, T. (2002). A fast and elitist multiobjective genetic algorithm: NSGA-II. IEEE Transactions on Evolutionary Computation 6(2), 182-197.
- Deb, K., Jain, H. (2014). An evolutionary many-objective optimization algorithm using reference-point-based nondominated sorting approach (NSGA-III). IEEE Transactions on Evolutionary Computation 18(4).
- Blank, J., Deb, K. (2020). pymoo: Multi-objective optimization in Python. IEEE Access 8.
- Goldberg, D. E., Lingle, R. (1985). Alleles, loci, and the traveling salesman problem. Proceedings of ICGA.
- Zitzler, E., Thiele, L. (1999). Multiobjective evolutionary algorithms: a comparative case study and the strength Pareto approach. IEEE Transactions on Evolutionary Computation 3(4).
- Ishibuchi, H. et al. (2015). Modified distance calculation in generational distance and inverted generational distance. EMO 2015.
- Vargha, A., Delaney, H. D. (2000). A critique and improvement of the CL common language effect size statistics of McGraw and Wong. Journal of Educational and Behavioral Statistics 25(2).
- Haimes, Y. Y., Lasdon, L. S., Wismer, D. A. (1971). On a bicriterion formulation of the problems of integrated system identification and system optimization. IEEE Transactions on Systems, Man, and Cybernetics 1(3).
- Cacchiani, V. et al. (2014). An overview of recovery models and algorithms for real-time railway rescheduling. Transportation Research Part B 63, 15-37. DOI 10.1016/j.trb.2014.01.009.
- Kloster, O., Luteberget, B., Mannino, C., Sartor, G. (2025). DISPLIB: a library of train dispatching problems. arXiv:2509.12254.

## Citation and license

Citation metadata is in `CITATION.cff`. The code is released under the MIT license (`LICENSE`). The data in `data/sample/` is under CC BY 4.0 as described above.
