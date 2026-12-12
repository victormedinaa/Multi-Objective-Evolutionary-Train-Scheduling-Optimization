"""Hand-built and randomly generated instances shared by the tests."""

import numpy as np
from hypothesis import strategies as st

from rail_resched.problem.instance import (
    Blockage,
    Infrastructure,
    Instance,
    PrimaryDelay,
    Station,
)


def line_instance(
    departures: list[int],
    runs: list[int],
    *,
    headway: int = 3,
    platforms: int = 3,
    turnaround: int = 0,
    penalty: int = 15,
    delays: tuple[PrimaryDelay, ...] = (),
    blockages: tuple[Blockage, ...] = (),
    dwell: int = 0,
) -> Instance:
    """Identical trains on a line with the given section running times."""
    n, sections = len(departures), len(runs)
    arrival = np.zeros((n, sections + 1), dtype=np.int64)
    departure = np.zeros((n, sections + 1), dtype=np.int64)
    for i, start in enumerate(departures):
        time = start
        departure[i, 0] = arrival[i, 0] = time
        for s, run in enumerate(runs, start=1):
            time += run
            arrival[i, s] = time
            time += dwell if s < sections else 0
            departure[i, s] = time
    return Instance(
        name="hand",
        stations=tuple(Station(f"s{k}", f"S{k}", float(k)) for k in range(sections + 1)),
        trip_ids=tuple(f"t{i}" for i in range(n)),
        scheduled_arrival=arrival,
        scheduled_departure=departure,
        weights=np.ones((n, sections), dtype=np.int64),
        cancellation_penalty_min=np.full(n, penalty, dtype=np.int64),
        infrastructure=Infrastructure(headway, platforms, turnaround),
        delays=delays,
        blockages=blockages,
    )


def conflict_instance() -> Instance:
    """Three trains ten minutes apart; the first one leaves 20 minutes late.

    Hand-computed outcomes (two sections of 5 minutes, headway 3, penalty 15):
    keep the order (78, 0, 0); cancel the late train (30, 1, 0); let the second train go
    first (46, 0, 1).
    """
    return line_instance([0, 10, 20], [5, 5], delays=(PrimaryDelay(0, 20),))


@st.composite
def instances(draw: st.DrawFn) -> Instance:
    """Small random instances with random delays and blockages."""
    n = draw(st.integers(1, 6))
    gaps = draw(st.lists(st.integers(0, 15), min_size=n, max_size=n))
    runs = draw(st.lists(st.integers(1, 8), min_size=1, max_size=4))
    delays = tuple(
        PrimaryDelay(train, minutes)
        for train, minutes in draw(
            st.dictionaries(st.integers(0, n - 1), st.integers(1, 40), max_size=2)
        ).items()
    )
    blockages = tuple(
        Blockage(section, start, start + length)
        for section, start, length in draw(
            st.lists(
                st.tuples(st.integers(1, len(runs)), st.integers(0, 60), st.integers(1, 40)),
                max_size=2,
            )
        )
    )
    return line_instance(
        list(np.cumsum(gaps).tolist()),
        runs,
        headway=draw(st.integers(0, 5)),
        platforms=draw(st.integers(1, 3)),
        turnaround=draw(st.integers(0, 20)),
        delays=delays,
        blockages=blockages,
        dwell=draw(st.integers(0, 2)),
    )
