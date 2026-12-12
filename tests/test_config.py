import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from rail_resched.cli import main
from rail_resched.config import RunConfig, load_config

SMOKE = Path(__file__).resolve().parents[1] / "configs" / "smoke.yaml"


def test_smoke_config_loads() -> None:
    assert load_config(SMOKE).seed == 0


def test_unknown_field_is_rejected() -> None:
    with pytest.raises(ValidationError):
        RunConfig.model_validate(
            {"seed": 0, "search": {"max_evaluations": 4, "population_size": 2}, "x": 1}
        )


def test_missing_file_raises(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_config(tmp_path / "absent.yaml")


def test_check_config_writes_metadata(tmp_path: Path) -> None:
    assert main(["check-config", "--config", str(SMOKE), "--out", str(tmp_path)]) == 0
    payload = json.loads((tmp_path / "run.json").read_text(encoding="utf-8"))
    assert payload["seed"] == 0
    assert payload["config"]["search"]["population_size"] == 20
    assert "numpy" in payload["packages"]
