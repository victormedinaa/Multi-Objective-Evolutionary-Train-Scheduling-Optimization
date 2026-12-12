"""Download the static GTFS archive with a SHA-256 record."""

import hashlib
import json
import logging
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

import httpx

from rail_resched.rt.store import atomic_write

LOGGER = logging.getLogger(__name__)
RENFE_CERCANIAS_GTFS_URL = "https://ssl.renfe.com/ftransit/Fichero_CER_FOMENTO/fomento_transit.zip"
RECORD_SUFFIX = ".json"


class ChecksumMismatchError(RuntimeError):
    """Raised when the downloaded archive does not have the expected SHA-256."""


@dataclass(frozen=True)
class FetchRecord:
    """Provenance of one downloaded feed.

    Attributes
    ----------
    url
        Source URL.
    sha256
        Hex digest of the archive.
    size_bytes
        Archive size.
    last_modified
        The server's ``Last-Modified`` header, which Renfe's licence asks reusers to state.
    fetched_utc
        ISO 8601 time of the download.
    """

    url: str
    sha256: str
    size_bytes: int
    last_modified: str | None
    fetched_utc: str


def fetch_gtfs(
    client: httpx.Client,
    url: str,
    destination: Path,
    now: datetime,
    expected_sha256: str | None = None,
) -> FetchRecord:
    """Download ``url`` to ``destination`` and write ``<destination>.json`` with its provenance.

    Raises
    ------
    httpx.HTTPStatusError
        If the server answers with an error status.
    ChecksumMismatchError
        If ``expected_sha256`` is given and differs; nothing is written in that case.
    """
    response = client.get(url, follow_redirects=True)
    response.raise_for_status()
    digest = hashlib.sha256(response.content).hexdigest()
    if expected_sha256 is not None and digest != expected_sha256.lower():
        raise ChecksumMismatchError(f"SHA-256 {digest} differs from expected {expected_sha256}")
    record = FetchRecord(
        url=url,
        sha256=digest,
        size_bytes=len(response.content),
        last_modified=response.headers.get("Last-Modified"),
        fetched_utc=now.isoformat(),
    )
    atomic_write(destination, response.content)
    write_record(record, record_path(destination))
    LOGGER.info("saved %s (%d bytes, sha256 %s)", destination, record.size_bytes, digest)
    return record


def record_path(archive: Path) -> Path:
    """Path of the provenance file next to ``archive``."""
    return archive.with_name(archive.name + RECORD_SUFFIX)


def write_record(record: FetchRecord, path: Path) -> None:
    """Write a provenance record as JSON."""
    atomic_write(path, (json.dumps(asdict(record), indent=2, sort_keys=True) + "\n").encode())


def read_record(path: Path) -> FetchRecord:
    """Read a provenance record written by :func:`write_record`."""
    return FetchRecord(**json.loads(path.read_text(encoding="utf-8")))
