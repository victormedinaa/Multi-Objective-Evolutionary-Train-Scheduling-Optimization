# Decisions

## Realtime feed URL and cadence

Context: the study could not fetch the feed (Transitland returned HTTP 403). On 2026-12-03 one manual `curl` of `https://gtfsrt.renfe.com/trip_updates.pb` returned HTTP 200, 32,854 bytes, a protobuf that `gtfs-realtime-bindings` decodes, 470 entities with `trip_id` values such as `3036J80903C3`, and `Cache-Control: max-age=30`.

Options: poll every 30 s (the cache lifetime) or every 60 s.

Choice: the default is 60 s, a config field. Delay distributions need the delay of a trip at several points in its run, not 30 s resolution, and 60 s halves storage.

Consequence: the URL stays the default in `configs/collect.yaml`, so no fallback URL was needed.

Status: accepted on 2026-12-14.

## Snapshot identity and idempotent restarts

Context: the feed is cached for 30 s, so consecutive polls often return the same message.

Options: name snapshots by local fetch time, or by the publisher's header timestamp.

Choice: the header timestamp names the file (`snapshots/<date>/<timestamp>.pb.gz`). A snapshot is stored only if that file does not exist. The checkpoint holds the last stored header timestamp and the last successful poll time.

Consequence: a restart, or a crash between writing the snapshot and the checkpoint, cannot create a duplicate. A header timestamp older than the checkpoint is rejected as `timestamp_regressed`. A header more than `max_clock_skew_s` away from the local clock is rejected as `clock_skew`, which also rejects a feed that has stopped updating.

## Gap definition

A gap is a range longer than `gap_threshold_s` between two successful polls. It is written to `gaps.jsonl` when the next poll succeeds, with the reason of the last failure (`http_503`, `timeout`, `truncated`, `invalid_protobuf`, `clock_skew` and so on), or `not_running` if the process was stopped. A stop by SIGINT or SIGTERM therefore shows up as a `not_running` gap after the next start.

## Realtime feed licence

Transitland's listing of the Renfe Cercanías GTFS-RT feed (https://www.transit.land/feeds/f-cercan%C3%ADas~renfe~rt) gives the licence as CC-BY-4.0. The feed response carries no licence and the Mobility Database page does not state one. https://data.renfe.com/legal, read on 2026-12-12, gives the general reuse conditions for the portal's datasets and does not mention the realtime feed, so it does not confirm the Transitland entry. The Transitland page itself refuses automated requests (HTTP 403), so the listing is cited as recorded in the 2026-12-03 landscape search.

Choice: raw snapshots stay out of git; if delays are calibrated, only fitted distribution parameters are committed, with the attribution "Origen de los datos: Renfe Operadora".

Status: accepted on 2026-12-13. The README cites the Transitland listing and states that data.renfe.com/legal does not confirm it.

## trip_id match rate

Not measured. It needs the static `fomento_transit.zip`; `collect-rt --summarize --static-gtfs <zip>` computes it from stored snapshots and writes it to `summary.json`.

## Static GTFS source, access and licence (checked 2026-12-12)

Context: the instances need a real timetable, and the licence decides whether a sample may ship in the repository.

Findings:
- The dataset page https://data.renfe.com/dataset/horarios-cercanias lists one GTFS resource at `https://ssl.renfe.com/ftransit/Fichero_CER_FOMENTO/fomento_transit.zip`, shows "Licencia: Creative Commons Attribution 4.0" and "Última actualización: Diciembre 12, 2026". The datos.gob.es entry (https://datos.gob.es/en/catalogo/ea0003337-horarios-cercanias1) links the same CC BY 4.0 licence and the same URL.
- A plain HTTPS GET with no login on 2026-12-12 17:30 UTC returned HTTP 200, 15,622,457 bytes, `Last-Modified: Sat, 12 Dec 2026 03:12:30 GMT`, SHA-256 `ce39a215f67e0f5bffb0ddc87167d38e7f98252f2887f204278495e3df4536cc`. The archive has `agency, calendar, routes, shapes, stops, stop_times, transfers, trips` but no `feed_info.txt` or `calendar_dates.txt`. The calendar runs from 2026-12-12 to 2027-01-10. The dataset page's own link checker reports an SSL error for this URL; my download had none.
- https://data.renfe.com/legal allows commercial and non-commercial reuse and suggests the citation "Origen de los datos: Renfe Operadora". It requires stating the last-update date, forbids distorting the meaning of the data or implying Renfe's participation or endorsement, and asks reusers to keep the update-date metadata. The exact wording is quoted in `data/sample/ATTRIBUTION.md`.

Choice: ship a verbatim extract of one route and one service day in `data/sample/` with `ATTRIBUTION.md` and the archive's provenance in `SOURCE.json`. `rail-resched fetch-gtfs` downloads the current feed and records its SHA-256 and `Last-Modified`. The feed is replaced daily, so instances are built from the frozen extract, not from whatever zip is current.

## Corridor: C3 northbound, Aranjuez to Chamartín

Context: the brief named C-3, C-4, C-5, C-7 and C-10 as candidates and asked me to check completeness against the feed.

Findings on the 2026-12-12 feed, Tuesday 2026-12-15: C3 has 56 trips in each direction. Every trip has stop times and they share one 13-stop pattern. All times are whole minutes and running times are identical across trips. C5 has 126 and 127 trips but two patterns (Humanes and Fuenlabrada ends). C4 is split into C4a and C4b with several patterns. C7 and C10 mix five or more patterns. C8b has three trips without stop times.

Choice: route `10T0008C3` (Aranjuez to Madrid-Chamartín-Clara Campoamor) on service `1048M` (2026-12-15). One pattern means every train in an instance faces the same infrastructure, and no trip is dropped.

Consequence: C3 shares the Atocha to Chamartín tunnel with C4, whose trains I do not model. Instances understate congestion on the last three sections. Trains of one direction run on their own track, so the other direction is ignored.

Status: accepted on 2026-12-14.

## Infrastructure and scenario values are assumptions

GTFS has no headways, block sections or platform counts, and I found no open source for them. The minimum headway (3 min), terminal platforms (2) and turnaround (15 min) in `configs/instances.yaml` are assumed values. The generator checks that the undisrupted timetable has zero delay under them. Delay magnitudes and blockage durations are also assumed scenario parameters, not observed delays. Passenger weights are uniform (1 per train and alighting station). A search of the data.renfe.com catalogue API on 2026-12-12 found `volumen-de-viajeros-por-franja-horaria-madrid` (CC BY 4.0, metadata dated 2020-04-01). It gives boardings and alightings per station and half-hour for 2018, keyed by codes that match the GTFS `stop_id` (for example 60103 Pinto). It does not split by line or direction, and Atocha, Sol and Nuevos Ministerios serve several lines. Turning it into per-train weights would need a direction split and a line split that I would have to assume, on 2018 data. I keep uniform weights; `weights` is a config field, so the 2018 counts can replace them without code changes.

Status: accepted on 2026-12-14.

## Decisions and objectives

Context: the first version's objectives did not conflict. The brief asks for passenger-weighted delay, cancelled or short-turned services, and timetable deviation.

Options for deviation: total retiming (equals the delay term, because trains never run early), or Kendall distance to the planned order.

Choice: dispatch order at the origin, cancellation flags and implicit earliest retiming. Objectives are weighted delay with a passenger-weighted cancellation penalty, the number of cancellations, and reordered pairs. Short-turning is left out. In a one-direction model its benefit, a train returning earlier, lies outside the model, so it would only behave as a partial cancellation. Cancelling costs each passenger the scheduled gap to the next C3 departure (for the last train of the day, the gap to the first train next day under the same timetable).

Consequence: three non-dominated points on a hand-built instance (`docs/model.md`). In blockage scenarios with identical trains, reordering gains nothing and the front collapses to two objectives.

Status: accepted on 2026-12-14.

## Exact solver: highspy

Checked 2026-12-12: highspy 1.16.1 on PyPI (MIT, wheels cp39 to cp315, so Python 3.12 is covered). Installed and exercised: `Highs.addBinary/addVariable/addConstr/minimize`, `setOptionValue("time_limit", s)`, `setOptionValue("mip_rel_gap", 0.0)`, and `getModelStatus()` returning `HighsModelStatus.kOptimal` or `kTimeLimit`. highspy is the optional `exact` extra; PuLP is not used.

## pymoo and PMX

Checked against the installed pymoo 0.6.2: `pymoo.operators.crossover` ships `binx, dex, erx, expx, hux, nox, ox, pcx, pntx, sbx, spx, ux` and no PMX; `pymoo.operators.mutation` has `inversion` and `bitflip`. The pymoo baselines therefore use my own PMX, inversion and bit-flip through an adapter, so both NSGA-II implementations get identical variation.

## Primary delays happen at the origin

Context: the dispatch order is one permutation for the whole line, with no overtaking between stations.

Choice: a primary delay is a late departure from Aranjuez (late crew or rolling stock), known when the dispatcher fixes the order. A delay at an intermediate station could only be overtaken at a station with passing tracks, which needs infrastructure data I do not have.

Consequence: the model cannot represent a train failing mid-route; blockages cover delays that arise downstream.

Status: accepted on 2026-12-14.

## MILP formulation

Context: the first formulation tied lateness to trains with `n^2 S` big-M rows. It did not finish one 8-train instance in two minutes.

Choice: lateness per position, `L_qs >= A_qs - sum_i x_iq a_is`, with one big-M on position occupancy. It needs weights that depend on the station only, which uniform weights satisfy; the MILP raises otherwise. The epsilon loop descends in `eps3` per `eps2` and uses the augmented objective `f1 + (f2 + f3)/(K + 1)` for lexicographic ties (argument in `docs/model.md`).

Consequence: all six small fronts are proven in 9 to 11 solves each, under 30 s per instance at a 60 s limit per solve. The MILP objective equals the simulator's for every solution, and enumeration of all 109,601 decisions per instance gives the same front (`results/exact/summary.csv`).

## Scoring every algorithm on its archive

Options: score the final population, or the non-dominated set of every evaluated solution.

Choice: the archive, for every algorithm. Random search has no population, and the question is how close each search gets to the exact front within the budget, not what its survival operator keeps.

Consequence: NSGA-II's numbers are slightly better than its final population alone would give.

## Budget, population and operator rates

Choice: 1,000 evaluations per run with population 20 (50 generations), about 0.9 % of the 109,601 decisions of an 8-train instance. PMX with pair probability 0.9, inversion with probability 0.3 per child, bit-flip 1/n, uniform crossover on bits, initial cancellation probability 1/n. Duplicate elimination is off in both NSGA-II implementations, as in Deb et al. (2002). These are reasonable defaults, not tuned values; the convergence curves show behaviour from 20 to 1,000 evaluations.

Status: accepted on 2026-12-14.

## Normalisation for IGD+ and hypervolume

Context: the first version divided an objective with zero range on the front by 1, so on small_04 (a single-point front) and in the flat third objective of small_02 and small_06 IGD+ mixed raw units into the normalised ones. Values then depended on the time unit and could not be compared across instances or with the 12 s sensitivity instances.

Options: divide a flat objective by 1 (unit-dependent), by a scale taken from outside the front such as the planned solution (not the front's own ideal and nadir), or drop it.

Choice: every IGD+ and hypervolume value is computed on objectives normalised by the reference front of its instance, mapping the front's ideal point to 0 and its nadir point to 1. The reference front is the exact front on small instances and the union front of the grid on medium and large ones, so union scores are normalised by the union front's ideal and nadir. An objective whose ideal equals its nadir is dropped: it contributes 0 to IGD+ distances and is not an axis of the hypervolume. A single-point front drops every objective, so IGD+ and the hypervolume ratio are undefined (NaN) there; such an instance is reported by the share of runs that found its point and is left out of the IGD+ and hypervolume columns, the tests and the Holm family. Hypervolume uses the reference point 1.1 in every kept objective and is reported as a ratio to the reference front's hypervolume. The ZDT check keeps raw IGD+ and the fixed point (1.1, 1.1): it compares my NSGA-II with pymoo on one problem at a time, so no cross-instance comparison depends on it.

Consequence: IGD+ and the hypervolume ratio are unchanged when an objective is rescaled (a property test multiplies the weighted delay by 5, the 12 s unit) and comparable across instances. A solution worse than the front only in a dropped objective is not penalised; the found column still counts it as a miss. small_04 no longer enters the IGD+ tests, which removes the one instance where first come, first served beat unaided NSGA-II on IGD+; its found column carries that result instead. In the unaided union grid five of the six union fronts are the single planned-order point that both rules return, so only medium_03 is tested on IGD+ there; the found column shows that no evolutionary run reaches the other five.

Status: accepted on 2026-12-14.

## Seeding with dispatching rules

Context: the planned order (FCFS, no cancellation) is on every exact front, as the only decision with `f2 = f3 = 0`. In the headline grid, runs started from random genomes found it in about half the runs.

Choice: `seed_with_rules` puts the FCFS and earliest-ready-first decisions in the first population. Every grid exists twice, unaided and seeded, with the same seeds and budget, and the README leads with the paired contrast: it is the finding.

Consequence: unaided search finds about half of each exact front and none of the planned-order points on 16 and 32 trains; seeded search finds every exact point. The rule rows are identical in both grids, so the seeded small grid does not rerun them.

Status: accepted on 2026-12-14.

## Union reference on medium and large instances

Context: no exact front exists beyond 8 trains, so the brief asks for the union of all non-dominated points found in a grid.

Choice: the union is built per grid from the algorithms in that grid. `results/union` and `results/union_seeded` therefore score against different references and their tables cannot be compared cell by cell.

Consequence: in the unseeded grid the union front is almost entirely the two rule points, because no evolutionary run reached the planned order at 16 or 32 trains within 1,000 evaluations. A union reference says which algorithm found the best known points, not how far anyone is from the true front.

## Headway sensitivity in 12 s units

Context: the minimum headway is assumed, so the small-instance comparison is repeated at 3 min ± 20 %. 2.4 and 3.6 min are not whole minutes, and the simulator, objectives and MILP work in integers.

Options: round to 2 and 4 min (± 33 %), move the whole model to seconds, or rescale only the sensitivity instances.

Choice: `scale-headway` multiplies every time of an instance by 5, so one unit is 12 s, and records `time_unit_s` and `headway_factor` in its `source`. Simulator and MILP are linear in time, so a rescaled instance has the same fronts with the weighted delay multiplied by 5; a property test checks this on random instances. Trains, weights and disruptions are those of the headline instances, which makes the comparison paired.

Consequence: weighted delays in `results/exact_headway_*` are in passenger-12 s units. Normalised IGD+ and hypervolume ratio are unit-free (see Normalisation for IGD+ and hypervolume).

Status: accepted on 2026-12-13.

## Testing a stochastic algorithm against a deterministic rule

Context: FCFS and earliest-ready-first run once per instance. The first analysis repeated that one IGD+ value 30 times and passed it to the two-sample Mann-Whitney test, which counted 29 copies as independent observations. On small_05 at 3 min it reported earliest-ready-first as significantly worse than NSGA-II (Holm p = 0.036) from what is one observation.

Options: a one-sample Wilcoxon signed-rank test of the 30 NSGA-II values against the rule's value, or an exact sign test.

Choice: the exact two-sided sign test (`scipy.stats.binomtest` on the runs above and below the rule's value, runs equal to it dropped). Per-instance IGD+ of unaided NSGA-II is bimodal with a long right tail, so the symmetry the signed-rank test assumes does not hold. On small_02 at 3.6 min, 8 runs beat the rule, 15 lose and 7 tie; the signed-rank p is 0.0018, set by a few runs with IGD+ above 5, while the sign test gives 0.21. The sign test also matches the effect size already reported: A12 against a single value is the share of runs that beat it, ties counted half. Its p-values stay in the Holm family of their grid. Two stochastic algorithms are still compared with the rank-sum test.

Consequence: earliest-ready-first loses its significant results on small_05 at 3 min, small_01 at 2.4 min and small_05 at 3.6 min, so its tally against NSGA-II becomes 0 / 0 / 5, 1 / 0 / 4 and 1 / 0 / 4. The FCFS tallies and every union-grid verdict are unchanged. The sign test has less power than the signed-rank test when its assumptions hold; with 30 runs it needs at least 21 on one side for a raw p below 0.05.

## Evaluations to recover the exact front

Context: seeded, every evolutionary run on the 8-train instances ends with the whole exact front, so IGD+, hypervolume and the found fraction tie and cannot rank the algorithms.

Options: harder exact instances, a rerun with finer logging, or the archive history already stored in every run record (one checkpoint per evaluation batch, 20 evaluations).

Choice: the stored history. A count is the first checkpoint whose archive contains every exact point, matched on equal objective vectors, so it is an upper bound at 20 evaluations. That is fine enough here: medians fall between 100 and 250. A run that never recovers the front is right-censored; quantiles are numpy's linear interpolation with censored runs sorted last, and a quantile that touches one is reported as not reached instead of being computed from the runs that did.

Consequence: the recovery table separates NSGA-III from both NSGA-II implementations, which the final-front tables could not. It is descriptive; no test is run on it. Unlike IGD+, it does not drop flat objectives, because a point must match exactly.
