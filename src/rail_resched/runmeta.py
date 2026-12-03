"""Provenance written next to every run output."""

import json
import logging
import subprocess
from importlib.metadata import version
from pathlib import Path

from rail_resched.config import RunConfig

LOGGER = logging.getLogger(__name__)
TRACKED_PACKAGES = ("numpy", "pydantic", "pyyaml", "rail-resched")


def git_sha() -> str | None:
    """Return the current commit SHA, or ``None`` outside a git checkout."""
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        LOGGER.warning("git SHA unavailable")
        return None
    return result.stdout.strip()


def write_run_metadata(config: RunConfig, out_dir: Path) -> Path:
    """Write the resolved config, git SHA, seed and package versions to ``out_dir``.

    Returns
    -------
    pathlib.Path
        Path of the written ``run.json``.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "config": config.model_dump(),
        "seed": config.seed,
        "git_sha": git_sha(),
        "packages": {name: version(name) for name in TRACKED_PACKAGES},
    }
    path = out_dir / "run.json"
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    LOGGER.info("wrote %s", path)
    return path
