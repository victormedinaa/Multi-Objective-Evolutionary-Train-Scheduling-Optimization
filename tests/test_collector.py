import gzip
import json
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from functools import partial
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import httpx
import pytest
from google.transit import gtfs_realtime_pb2

from rail_resched.cli import main
from rail_resched.rt.collector import NOT_RUNNING, Collector, PollOutcome
from rail_resched.rt.config import CollectorConfig, load_collector_config
from rail_resched.rt.feed import PollError, parse_snapshot
from rail_resched.rt.store import SnapshotStore, atomic_write
from rail_resched.rt.summary import match_stats, summarize

T0 = 1_800_000_000


def feed_bytes(timestamp: int, trip_ids: tuple[str, ...] = ("A1", "B2")) -> bytes:
    message = gtfs_realtime_pb2.FeedMessage()
    message.header.gtfs_realtime_version = "2.0"
    message.header.timestamp = timestamp
    for trip_id in trip_ids:
        entity = message.entity.add()
        entity.id = trip_id
        entity.trip_update.trip.trip_id = trip_id
    return message.SerializeToString()


class FakeClock:
    def __init__(self, start: float) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def wait(self, seconds: float) -> bool:
        self.now += seconds
        return False


def make_collector(
    tmp_path: Path, handler: Callable[[httpx.Request], httpx.Response], clock: FakeClock
) -> Collector:
    config = CollectorConfig(out_dir=tmp_path, poll_interval_s=30, gap_threshold_s=100)
    store = SnapshotStore(tmp_path)
    store.open()
    client = httpx.Client(transport=httpx.MockTransport(handler))
    return Collector(config, client, store, clock, clock.wait)


def serving(bodies: list[bytes]) -> Callable[[httpx.Request], httpx.Response]:
    queue = list(bodies)

    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=queue.pop(0))

    return handler


def test_stores_snapshot_and_skips_duplicate_timestamp(tmp_path: Path) -> None:
    clock = FakeClock(T0 + 5)
    body = feed_bytes(T0)
    collector = make_collector(tmp_path, serving([body, body]), clock)
    assert collector.poll_once() is PollOutcome.STORED
    clock.now += 30
    assert collector.poll_once() is PollOutcome.DUPLICATE
    stored = collector.store.iter_snapshots()
    assert len(stored) == 1
    assert gzip.decompress(stored[0].read_bytes()) == body


def test_quick_restart_is_idempotent(tmp_path: Path) -> None:
    clock = FakeClock(T0 + 5)
    body = feed_bytes(T0)
    make_collector(tmp_path, serving([body]), clock).poll_once()
    clock.now += 20
    restarted = make_collector(tmp_path, serving([body]), clock)
    assert restarted.poll_once() is PollOutcome.DUPLICATE
    assert len(restarted.store.iter_snapshots()) == 1
    assert restarted.store.read_gaps() == []


def test_restart_after_downtime_logs_not_running_gap(tmp_path: Path) -> None:
    clock = FakeClock(T0 + 5)
    make_collector(tmp_path, serving([feed_bytes(T0)]), clock).poll_once()
    clock.now = T0 + 1005
    restarted = make_collector(tmp_path, serving([feed_bytes(T0 + 1000)]), clock)
    assert restarted.poll_once() is PollOutcome.STORED
    (gap,) = restarted.store.read_gaps()
    assert (gap.start, gap.end, gap.reason) == (T0 + 5, T0 + 1005, NOT_RUNNING)
    assert len(restarted.store.iter_snapshots()) == 2


@pytest.mark.parametrize(
    ("response", "reason"),
    [
        (httpx.Response(503), "http_503"),
        (httpx.Response(403), "http_403"),
        (httpx.Response(200, content=feed_bytes(T0)[:-7]), "invalid_protobuf"),
        (httpx.Response(200, content=b"<html>not a feed</html>"), "invalid_protobuf"),
        (httpx.Response(200, content=b""), "invalid_protobuf"),
        (httpx.Response(200, content=feed_bytes(T0 + 4000)), "clock_skew"),
    ],
)
def test_failures_are_classified_and_store_nothing(
    tmp_path: Path, response: httpx.Response, reason: str
) -> None:
    clock = FakeClock(T0 + 5)
    collector = make_collector(tmp_path, lambda _request: response, clock)
    assert collector.poll_once() is PollOutcome.FAILED
    assert collector.state.last_reason == reason
    assert collector.store.iter_snapshots() == []


@pytest.mark.parametrize(
    ("error", "reason"),
    [
        (httpx.ReadTimeout("slow"), "timeout"),
        (httpx.ConnectError("down"), "network"),
        (httpx.RemoteProtocolError("incomplete body"), "truncated"),
    ],
)
def test_transport_errors_are_classified(
    tmp_path: Path, error: httpx.HTTPError, reason: str
) -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        raise error

    collector = make_collector(tmp_path, handler, FakeClock(T0))
    assert collector.poll_once() is PollOutcome.FAILED
    assert collector.state.last_reason == reason


def test_outage_is_logged_as_gap_with_reason(tmp_path: Path) -> None:
    clock = FakeClock(T0 + 5)
    responses = [
        httpx.Response(200, content=feed_bytes(T0)),
        httpx.Response(503),
        httpx.Response(503),
        httpx.Response(200, content=feed_bytes(T0 + 300)),
    ]
    collector = make_collector(tmp_path, lambda _request: responses.pop(0), clock)
    collector.poll_once()
    for offset in (100, 200, 305):
        clock.now = T0 + offset
        collector.poll_once()
    (gap,) = collector.store.read_gaps()
    assert (gap.start, gap.end, gap.reason, gap.failed_polls) == (T0 + 5, T0 + 305, "http_503", 2)


def test_timestamp_regression_is_rejected(tmp_path: Path) -> None:
    clock = FakeClock(T0 + 100)
    collector = make_collector(tmp_path, serving([feed_bytes(T0 + 50), feed_bytes(T0)]), clock)
    collector.poll_once()
    assert collector.poll_once() is PollOutcome.FAILED
    assert collector.state.last_reason == "timestamp_regressed"


def test_run_stops_when_wait_reports_stop_and_backs_off(tmp_path: Path) -> None:
    clock = FakeClock(T0)
    waits: list[float] = []

    def wait(seconds: float) -> bool:
        waits.append(seconds)
        clock.now += seconds
        return len(waits) == 3

    config = CollectorConfig(out_dir=tmp_path, poll_interval_s=30, max_backoff_s=100)
    store = SnapshotStore(tmp_path)
    store.open()
    client = httpx.Client(transport=httpx.MockTransport(lambda _r: httpx.Response(500)))
    assert Collector(config, client, store, clock, wait).run() == 3
    assert waits == [60.0, 100.0, 100.0]


def test_interrupted_write_leaves_old_file_and_temp_is_cleaned(tmp_path: Path) -> None:
    target = tmp_path / "checkpoint.json"
    atomic_write(target, b"old")
    (tmp_path / "checkpoint.json.tmp").write_bytes(b"partial")
    store = SnapshotStore(tmp_path)
    store.open()
    assert target.read_bytes() == b"old"
    assert not (tmp_path / "checkpoint.json.tmp").exists()


def test_corrupt_checkpoint_raises(tmp_path: Path) -> None:
    store = SnapshotStore(tmp_path)
    store.checkpoint_path.write_text("{not json")
    with pytest.raises(ValueError, match="corrupt checkpoint"):
        store.load_checkpoint()


def test_parse_snapshot_rejects_missing_timestamp() -> None:
    with pytest.raises(PollError) as caught:
        parse_snapshot(feed_bytes(0))
    assert caught.value.reason == "invalid_protobuf"


def test_summary_reports_range_gaps_and_match_rate(tmp_path: Path) -> None:
    clock = FakeClock(T0 + 5)
    bodies = [feed_bytes(T0, ("A1", "B2")), feed_bytes(T0 + 600, ("A1", "Z9"))]
    collector = make_collector(tmp_path, serving(bodies), clock)
    collector.poll_once()
    clock.now = T0 + 605
    collector.poll_once()
    summary = summarize(collector.store, frozenset({"A1", "B2", "C3"}))
    assert summary.snapshot_count == 2
    assert summary.first_snapshot_utc == "2027-01-15T08:00:00+00:00"
    assert summary.gap_count == 1
    assert summary.gap_seconds == 600
    assert summary.match is not None
    assert (summary.match.realtime_trips, summary.match.matched_trips) == (3, 2)
    assert summary.match.match_rate == pytest.approx(2 / 3)
    assert json.loads(collector.store.summary_path.read_text())["snapshot_count"] == 2
    assert match_stats([], frozenset()).match_rate is None


def serve_feed(body: bytes) -> tuple[HTTPServer, threading.Thread]:
    class Feed(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, format: str, *args: object) -> None:
            return

    server = HTTPServer(("127.0.0.1", 0), partial(Feed))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


def test_cli_collects_from_local_server_and_summarizes(tmp_path: Path) -> None:
    body = feed_bytes(int(time.time()))
    server, thread = serve_feed(body)
    out = tmp_path / "rt"
    config = tmp_path / "collect.yaml"
    config.write_text(
        f"feed_url: http://127.0.0.1:{server.server_port}/trip_updates.pb\n"
        f"out_dir: {out}\npoll_interval_s: 0.01\n"
    )
    try:
        assert main(["collect-rt", "--config", str(config), "--max-polls", "3"]) == 0
    finally:
        server.shutdown()
        thread.join()
    assert len(list(out.glob("snapshots/*/*.pb.gz"))) == 1
    assert json.loads((out / "summary.json").read_text())["snapshot_count"] == 1
    assert main(["collect-rt", "--config", str(config), "--summarize"]) == 0


def test_sigterm_stops_cleanly_and_writes_summary(tmp_path: Path) -> None:
    server, thread = serve_feed(feed_bytes(int(time.time())))
    out = tmp_path / "rt"
    config = tmp_path / "collect.yaml"
    config.write_text(
        f"feed_url: http://127.0.0.1:{server.server_port}/trip_updates.pb\n"
        f"out_dir: {out}\npoll_interval_s: 3600\n"
    )
    argv = ["collect-rt", "--config", str(config)]
    code = f"from rail_resched.cli import main; raise SystemExit(main({argv!r}))"
    process = subprocess.Popen([sys.executable, "-c", code])
    try:
        deadline = time.time() + 20
        while not list(out.glob("snapshots/*/*.pb.gz")) and time.time() < deadline:
            time.sleep(0.05)
        process.send_signal(signal.SIGTERM)
        assert process.wait(timeout=20) == 0
    finally:
        process.kill()
        server.shutdown()
        thread.join()
    assert json.loads((out / "summary.json").read_text())["snapshot_count"] == 1
    assert not list(out.rglob("*.tmp"))


def test_committed_collector_config_is_valid() -> None:
    config = load_collector_config(Path("configs/collect.yaml"))
    assert config.feed_url == "https://gtfsrt.renfe.com/trip_updates.pb"
