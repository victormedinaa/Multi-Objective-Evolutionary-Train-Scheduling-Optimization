"""Provenance written next to every run output."""

import json
import logging
import subprocess
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from pydantic import BaseModel

LOGGER = logging.getLogger(__name__)
TRACKED_PACKAGES = (
    "highspy",
    "matplotlib",
    "numpy",
    "pydantic",
    "pymoo",
    "pyyaml",
    "rail-resched",
    "scipy",
)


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


def tracked_tree_clean() -> bool | None:
    """Whether tracked files match ``HEAD``; untracked files are ignored, ``None`` outside git."""
    try:
        result = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=no"],
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        LOGGER.warning("git status unavailable")
        return None
    return result.stdout.strip() == ""


def package_versions() -> dict[str, str | None]:
    """Installed versions of the packages that can change results."""
    return {name: _version_or_none(name) for name in TRACKED_PACKAGES}


def write_run_metadata(config: BaseModel, seed: int, out_dir: Path) -> Path:
    """Write the resolved config, git SHA, seed and package versions to ``out_dir``.

    Returns
    -------
    pathlib.Path
        Path of the written ``run.json``.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "config": config.model_dump(mode="json"),
        "seed": seed,
        "git_sha": git_sha(),
        "packages": package_versions(),
    }
    path = out_dir / "run.json"
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    LOGGER.info("wrote %s", path)
    return path


def _version_or_none(name: str) -> str | None:
    try:
        return version(name)
    except PackageNotFoundError:
        return None
