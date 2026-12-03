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
