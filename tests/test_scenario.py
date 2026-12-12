from pathlib import Path

import pytest

from rail_resched.data.gtfs import load_corridor
from rail_resched.data.scenario import (
    InstanceSetConfig,
    build_instance_set,
    late_trains_under_plan,
    load_instance_set_config,
    next_service_gaps,
)
from rail_resched.problem.instance import InstanceError, instance_to_dict

CONFIG = Path(__file__).parents[1] / "configs" / "instances.yaml"


def small_config(**changes: object) -> InstanceSetConfig:
    config = load_instance_set_config(CONFIG)
    root = CONFIG.parents[1]
    sizes = {"small": {"count": 2, "trains": 5}}
    payload = config.model_dump() | {"gtfs": root / config.gtfs, "sizes": sizes} | changes
    return InstanceSetConfig.model_validate(payload)


def test_same_seed_gives_identical_instances():
    first = [instance_to_dict(i) for i in build_instance_set(small_config(), {})]
    second = [instance_to_dict(i) for i in build_instance_set(small_config(), {})]
    assert first == second
    assert [i["name"] for i in first] == ["small_01", "small_02"]


def test_other_seed_gives_other_instances():
    first = [instance_to_dict(i) for i in build_instance_set(small_config(), {})]
    other = [instance_to_dict(i) for i in build_instance_set(small_config(seed=7), {})]
    assert first != other


def test_instances_alternate_kinds_and_need_a_decision():
    delay, blockage = build_instance_set(small_config(), {})
    assert delay.delays
    assert not delay.blockages
    assert blockage.blockages
    assert not blockage.delays
    for instance in (delay, blockage):
        assert late_trains_under_plan(instance) >= 2
        assert instance.source["assumed"]


def test_infrastructure_that_delays_the_plan_is_rejected():
    infrastructure = {"headway_min": 40, "terminal_platforms": 1, "turnaround_min": 0}
    with pytest.raises(InstanceError):
        build_instance_set(small_config(infrastructure=infrastructure), {})


def test_cancellation_penalty_is_gap_to_next_service_wrapping_midnight():
    config = small_config()
    corridor = load_corridor(config.gtfs, config.route_id, config.service_date)
    gaps = next_service_gaps(corridor)
    departures = [trip.departure[0] for trip in corridor.trips]
    assert gaps[0] == departures[1] - departures[0]
    assert gaps[-1] == departures[0] + 1440 - departures[-1]
    assert min(gaps) > 0
