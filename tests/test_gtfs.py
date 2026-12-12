import hashlib
import json
import zipfile
from datetime import UTC, date, datetime
from pathlib import Path

import httpx
import pytest

from rail_resched.data.fetch import ChecksumMismatchError, fetch_gtfs, record_path
from rail_resched.data.gtfs import GtfsError, load_corridor, to_minutes
from rail_resched.data.sample import slice_feed

TUESDAY = date(2026, 12, 15)
TABLES = {
    "agency.txt": "agency_id,agency_name\nA  ,Agency  \n",
    "routes.txt": "route_id,route_short_name\nR1  ,C3  \nR2  ,C4  \n",
    "calendar.txt": (
        "service_id,monday,tuesday,wednesday,thursday,friday,saturday,sunday,start_date,end_date\n"
        "WK  ,1,1,1,1,1,0,0,20261201,20261231\n"
        "SU  ,0,0,0,0,0,0,1,20261201,20261231\n"
    ),
    "trips.txt": (
        "route_id,service_id,trip_id\n"
        "R1  ,WK  ,late  \nR1  ,WK  ,early  \nR1  ,SU  ,sunday  \n"
        "R1  ,WK  ,short  \nR2  ,WK  ,other  \n"
    ),
    "stop_times.txt": (
        "trip_id,arrival_time,departure_time,stop_id,stop_sequence\n"
        "late  ,08:00:00,08:00:00,A  ,001\nlate  ,08:10:00,08:11:00,B  ,002\n"
        "late  ,24:20:00,24:20:00,C  ,003\n"
        "early  ,07:00:00,07:00:00,A  ,001\nearly  ,07:10:00,07:11:00,B  ,002\n"
        "early  ,07:20:00,07:20:00,C  ,003\n"
        "sunday  ,09:00:00,09:00:00,A,001\n"
        "short  ,06:00:00,06:00:00,A,001\nshort  ,06:10:00,06:10:00,B,002\n"
        "other  ,05:00:00,05:00:00,X,001\n"
    ),
    "stops.txt": (
        "stop_id,stop_name,stop_lat,stop_lon\n"
        "A  ,Alpha  ,40.0,-3.7\nB  ,Beta  ,40.1,-3.7\nC  ,Gamma  ,40.2,-3.7\nX  ,Ext  ,41.0,-3.0\n"
    ),
}


@pytest.fixture
def feed(tmp_path: Path) -> Path:
    path = tmp_path / "feed.zip"
    with zipfile.ZipFile(path, "w") as archive:
        for name, text in TABLES.items():
            archive.writestr(name, text)
    return path


def test_corridor_keeps_dominant_pattern_in_departure_order(feed):
    corridor = load_corridor(feed, "R1", TUESDAY)
    assert [trip.trip_id for trip in corridor.trips] == ["early", "late"]
    assert [station.name for station in corridor.stations] == ["Alpha", "Beta", "Gamma"]
    assert corridor.trips[1].arrival == (480, 490, 1460)
    assert corridor.stations[1].km == pytest.approx(11.12, abs=0.01)


def test_corridor_without_service_on_date_fails(feed):
    with pytest.raises(GtfsError):
        load_corridor(feed, "R2", date(2026, 12, 13))


def test_non_minute_times_are_rejected():
    with pytest.raises(GtfsError):
        to_minutes("07:00:30")


def test_slice_reloads_to_the_same_corridor(feed, tmp_path):
    counts = slice_feed(feed, "R1", TUESDAY, tmp_path / "slice")
    assert counts["trips.txt"] == 3
    assert counts["stops.txt"] == 3
    assert load_corridor(tmp_path / "slice", "R1", TUESDAY) == load_corridor(feed, "R1", TUESDAY)
    assert "early  ,07:00:00" in (tmp_path / "slice" / "stop_times.txt").read_text()


def _client(body: bytes, status: int = 200) -> httpx.Client:
    headers = {"Last-Modified": "Sat, 12 Dec 2026 03:12:30 GMT"}
    response = httpx.Response(status, content=body, headers=headers)
    return httpx.Client(transport=httpx.MockTransport(lambda _: response))


def test_fetch_writes_archive_and_provenance(tmp_path):
    body = b"zip bytes"
    destination = tmp_path / "feed.zip"
    now = datetime(2026, 12, 12, tzinfo=UTC)
    record = fetch_gtfs(_client(body), "https://example.org/f.zip", destination, now)
    assert destination.read_bytes() == body
    assert record.sha256 == hashlib.sha256(body).hexdigest()
    saved = json.loads(record_path(destination).read_text())
    assert saved["last_modified"] == "Sat, 12 Dec 2026 03:12:30 GMT"


def test_fetch_with_wrong_checksum_writes_nothing(tmp_path):
    destination = tmp_path / "feed.zip"
    now = datetime(2026, 12, 12, tzinfo=UTC)
    with pytest.raises(ChecksumMismatchError):
        fetch_gtfs(_client(b"x"), "https://example.org/f.zip", destination, now, "00" * 32)
    assert not destination.exists()


def test_fetch_raises_on_http_error(tmp_path):
    now = datetime(2026, 12, 12, tzinfo=UTC)
    with pytest.raises(httpx.HTTPStatusError):
        fetch_gtfs(_client(b"", 503), "https://example.org/f.zip", tmp_path / "f.zip", now)
