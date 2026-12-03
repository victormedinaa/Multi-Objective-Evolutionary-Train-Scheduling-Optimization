"""Configuration of the GTFS-Realtime collector."""

from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field


class CollectorConfig(BaseModel):
    """Settings of one collection campaign.

    Attributes
    ----------
    feed_url
        Trip-updates endpoint.
    poll_interval_s
        Seconds between polls after a success.
    connect_timeout_s
        Seconds allowed to open the connection.
    read_timeout_s
        Seconds allowed between received chunks.
    max_backoff_s
        Upper bound of the wait after consecutive failures.
    max_clock_skew_s
        Largest accepted difference in seconds between the local clock and the
        feed header timestamp; snapshots outside it are rejected.
    gap_threshold_s
        Time without a successful poll after which the next success logs a gap.
    max_body_bytes
        Responses larger than this are rejected.
    user_agent
        Value of the ``User-Agent`` header.
    out_dir
        Directory holding snapshots, checkpoint, gap log and summary.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    feed_url: str = "https://gtfsrt.renfe.com/trip_updates.pb"
    poll_interval_s: float = Field(default=60.0, gt=0)
    connect_timeout_s: float = Field(default=10.0, gt=0)
    read_timeout_s: float = Field(default=20.0, gt=0)
    max_backoff_s: float = Field(default=600.0, gt=0)
    max_clock_skew_s: float = Field(default=600.0, gt=0)
    gap_threshold_s: float = Field(default=180.0, gt=0)
    max_body_bytes: int = Field(default=20_000_000, gt=0)
    user_agent: str = "rail-resched-collector/0.1"
    out_dir: Path = Path("data/rt")


def load_collector_config(path: Path) -> CollectorConfig:
    """Read and validate a collector YAML file.

    Raises
    ------
    FileNotFoundError
        If ``path`` does not exist.
    pydantic.ValidationError
        If the content does not match :class:`CollectorConfig`.
    """
    if not path.is_file():
        raise FileNotFoundError(f"collector configuration not found: {path}")
    return CollectorConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
