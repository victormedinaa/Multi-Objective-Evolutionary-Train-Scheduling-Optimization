# Decisions

## Realtime feed URL and cadence

Context: the study could not fetch the feed (Transitland returned HTTP 403). On 2026-12-03 one manual `curl` of `https://gtfsrt.renfe.com/trip_updates.pb` returned HTTP 200, 32,854 bytes, a protobuf that `gtfs-realtime-bindings` decodes, 470 entities with `trip_id` values such as `3036J80903C3`, and `Cache-Control: max-age=30`.

Options: poll every 30 s (the cache lifetime) or every 60 s.

Choice: the default is 60 s, a config field. Delay distributions need the delay of a trip at several points in its run, not 30 s resolution, and 60 s halves storage.

Consequence: the URL stays the default in `configs/collect.yaml`, so no fallback URL was needed.

## Snapshot identity and idempotent restarts

Context: the feed is cached for 30 s, so consecutive polls often return the same message.

Options: name snapshots by local fetch time, or by the publisher's header timestamp.

Choice: the header timestamp names the file (`snapshots/<date>/<timestamp>.pb.gz`). A snapshot is stored only if that file does not exist. The checkpoint holds the last stored header timestamp and the last successful poll time.

Consequence: a restart, or a crash between writing the snapshot and the checkpoint, cannot create a duplicate. A header timestamp older than the checkpoint is rejected as `timestamp_regressed`. A header more than `max_clock_skew_s` away from the local clock is rejected as `clock_skew`, which also rejects a feed that has stopped updating.

## Gap definition

A gap is a range longer than `gap_threshold_s` between two successful polls. It is written to `gaps.jsonl` when the next poll succeeds, with the reason of the last failure (`http_503`, `timeout`, `truncated`, `invalid_protobuf`, `clock_skew` and so on), or `not_running` if the process was stopped. A stop by SIGINT or SIGTERM therefore shows up as a `not_running` gap after the next start.

## Realtime feed licence

Not verified. The feed response carries no licence. Transitland lists CC-BY-4.0 and the Mobility Database does not state one. Until the author checks data.renfe.com/legal and the dataset page, raw snapshots stay out of git and only fitted delay-distribution parameters are committed.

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

## Infrastructure and scenario values are assumptions

GTFS has no headways, block sections or platform counts, and I found no open source for them. The minimum headway (3 min), terminal platforms (2) and turnaround (15 min) in `configs/instances.yaml` are assumed values. The generator checks that the undisrupted timetable has zero delay under them. Delay magnitudes and blockage durations are also assumed scenario parameters, not observed delays. Passenger weights are uniform (1 per train and alighting station). A search of the data.renfe.com catalogue API on 2026-12-12 found `volumen-de-viajeros-por-franja-horaria-madrid` (CC BY 4.0, metadata dated 2020-04-01). It gives boardings and alightings per station and half-hour for 2018, keyed by codes that match the GTFS `stop_id` (for example 60103 Pinto). It does not split by line or direction, and Atocha, Sol and Nuevos Ministerios serve several lines. Turning it into per-train weights would need a direction split and a line split that I would have to assume, on 2018 data. I keep uniform weights and leave this source as an option for the author; `weights` is a config field.

## Decisions and objectives

Context: the first version's objectives did not conflict. The brief asks for passenger-weighted delay, cancelled or short-turned services, and timetable deviation.

Options for deviation: total retiming (equals the delay term, because trains never run early), or Kendall distance to the planned order.

Choice: dispatch order at the origin, cancellation flags and implicit earliest retiming. Objectives are weighted delay with a passenger-weighted cancellation penalty, the number of cancellations, and reordered pairs. Short-turning is left out. In a one-direction model its benefit, a train returning earlier, lies outside the model, so it would only behave as a partial cancellation. Cancelling costs each passenger the scheduled gap to the next C3 departure (for the last train of the day, the gap to the first train next day under the same timetable).

Consequence: three non-dominated points on a hand-built instance (`docs/model.md`). In blockage scenarios with identical trains, reordering gains nothing and the front collapses to two objectives.

## Exact solver: highspy

Checked 2026-12-12: highspy 1.16.1 on PyPI (MIT, wheels cp39 to cp315, so Python 3.12 is covered). Installed and exercised: `Highs.addBinary/addVariable/addConstr/minimize`, `setOptionValue("time_limit", s)`, `setOptionValue("mip_rel_gap", 0.0)`, and `getModelStatus()` returning `HighsModelStatus.kOptimal` or `kTimeLimit`. highspy is the optional `exact` extra; PuLP is not used.

## pymoo and PMX

Checked against the installed pymoo 0.6.2: `pymoo.operators.crossover` ships `binx, dex, erx, expx, hux, nox, ox, pcx, pntx, sbx, spx, ux` and no PMX; `pymoo.operators.mutation` has `inversion` and `bitflip`. The pymoo baselines therefore use my own PMX, inversion and bit-flip through an adapter, so both NSGA-II implementations get identical variation.
