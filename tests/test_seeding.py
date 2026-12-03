import numpy as np
from hypothesis import given
from hypothesis import strategies as st

from rail_resched.seeding import spawn_generators


@given(seed=st.integers(min_value=0, max_value=2**32), count=st.integers(min_value=1, max_value=8))
def test_same_seed_same_streams(seed: int, count: int) -> None:
    first = [g.random(4) for g in spawn_generators(seed, count)]
    second = [g.random(4) for g in spawn_generators(seed, count)]
    assert all(np.array_equal(a, b) for a, b in zip(first, second, strict=True))


def test_streams_are_distinct() -> None:
    a, b = spawn_generators(0, 2)
    assert not np.array_equal(a.random(8), b.random(8))
