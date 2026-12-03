"""Fetching and validating one trip-updates snapshot."""

from dataclasses import dataclass

import httpx
from google.protobuf.message import DecodeError
from google.transit import gtfs_realtime_pb2

from rail_resched.rt.config import CollectorConfig


class PollError(Exception):
    """A poll failed; ``reason`` is a short machine-readable tag for the gap log."""

    def __init__(self, reason: str, detail: str) -> None:
        super().__init__(f"{reason}: {detail}")
        self.reason = reason


@dataclass(frozen=True)
class Snapshot:
    """A validated feed response.

    Attributes
    ----------
    feed_timestamp
        Header timestamp in POSIX seconds, set by the publisher.
    body
        Raw protobuf bytes exactly as received.
    entity_count
        Number of entities in the feed.
    """

    feed_timestamp: int
    body: bytes
    entity_count: int


def parse_snapshot(body: bytes) -> Snapshot:
    """Decode ``body`` and check that it is a complete trip-updates feed.

    Raises
    ------
    PollError
        With reason ``invalid_protobuf`` if decoding fails or the header
        timestamp is missing.
    """
    message = gtfs_realtime_pb2.FeedMessage()
    try:
        message.ParseFromString(body)
    except DecodeError as error:
        raise PollError("invalid_protobuf", str(error)) from error
    if not message.header.timestamp:
        raise PollError("invalid_protobuf", "header timestamp missing")
    return Snapshot(message.header.timestamp, body, len(message.entity))


def fetch_snapshot(client: httpx.Client, config: CollectorConfig) -> Snapshot:
    """Download and validate one snapshot.

    Raises
    ------
    PollError
        With reason ``timeout``, ``network``, ``http_<status>``, ``too_large``,
        ``truncated`` or ``invalid_protobuf``.
    """
    try:
        response = client.get(config.feed_url)
    except httpx.TimeoutException as error:
        raise PollError("timeout", str(error)) from error
    except httpx.RemoteProtocolError as error:
        raise PollError("truncated", str(error)) from error
    except httpx.TransportError as error:
        raise PollError("network", str(error)) from error
    if response.status_code != httpx.codes.OK:
        raise PollError(f"http_{response.status_code}", config.feed_url)
    if len(response.content) > config.max_body_bytes:
        raise PollError("too_large", f"{len(response.content)} bytes")
    if not response.content:
        raise PollError("invalid_protobuf", "empty body")
    return parse_snapshot(response.content)


def build_client(config: CollectorConfig) -> httpx.Client:
    """Create the HTTP client with the configured timeouts and user agent."""
    timeout = httpx.Timeout(config.read_timeout_s, connect=config.connect_timeout_s)
    return httpx.Client(
        timeout=timeout, headers={"User-Agent": config.user_agent}, follow_redirects=True
    )
