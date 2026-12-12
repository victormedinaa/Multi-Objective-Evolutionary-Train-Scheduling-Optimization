import numpy as np
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.extra.numpy import arrays
from pymoo.indicators.hv import HV

from factories import conflict_instance
from rail_resched.evaluation.indicators import hypervolume, igd_plus, score
from rail_resched.exact.epsilon import epsilon_constraint_front
from rail_resched.moea.nsga2 import NSGA2Config, run_nsga2
from rail_resched.moea.permutation_variation import PermutationFlagsVariation, invert, pmx
from rail_resched.moea.real_variation import RealVariation
from rail_resched.moea.sorting import crowding_distance, domination_matrix, non_dominated_ranks
from rail_resched.moea.zdt import Zdt
from rail_resched.pareto import dominates
from rail_resched.problem.rescheduling import ReschedulingProblem

PERMUTATIONS = st.integers(1, 12).flatmap(
    lambda n: st.tuples(
        st.permutations(range(n)), st.permutations(range(n)), st.integers(0, 2**32 - 1)
    )
)
OBJECTIVES = arrays(
    np.float64, st.tuples(st.integers(1, 25), st.integers(1, 3)), elements=st.integers(0, 5)
)


@given(PERMUTATIONS)
def test_pmx_and_inversion_return_permutations(case):
    first, second, seed = case
    rng = np.random.default_rng(seed)
    a, b = pmx(rng, np.array(first), np.array(second))
    for child in (a, b, invert(rng, a)):
        assert sorted(child.tolist()) == sorted(first)


@given(st.integers(1, 9), st.integers(0, 2**32 - 1))
def test_variation_offspring_are_valid_genomes(n, seed):
    rng = np.random.default_rng(seed)
    variation = PermutationFlagsVariation(n)
    children = variation.offspring(rng, variation.sample(rng, 6))
    assert (np.sort(children[:, :n], axis=1) == np.arange(n)).all()
    assert set(np.unique(children[:, n:])) <= {0, 1}


@given(OBJECTIVES)
def test_ranks_match_brute_force_peeling(points):
    ranks = non_dominated_ranks(points, np.zeros(len(points)))
    remaining = list(range(len(points)))
    rank = 0
    while remaining:
        front = [
            i for i in remaining if not any(dominates(points[j], points[i]) for j in remaining)
        ]
        assert sorted(np.flatnonzero(ranks == rank).tolist()) == front
        remaining = [i for i in remaining if i not in front]
        rank += 1


def test_constrained_domination_rules():
    objectives = np.array([[5.0, 5.0], [0.0, 0.0], [1.0, 1.0], [6.0, 0.0]])
    violation = np.array([0.0, 2.0, 1.0, 0.0])
    matrix = domination_matrix(objectives, violation)
    assert matrix[0, 1]
    assert matrix[0, 2]
    assert matrix[2, 1]
    assert not matrix[1, 2]
    assert not matrix[0, 3]
    assert not matrix[3, 0]


def test_boundary_points_get_infinite_crowding():
    points = np.array([[0.0, 4.0], [1.0, 2.0], [2.0, 1.0], [4.0, 0.0]])
    distance = crowding_distance(points)
    assert np.isinf(distance[[0, 3]]).all()
    np.testing.assert_allclose(distance[1:3], [2 / 4 + 3 / 4, 3 / 4 + 2 / 4])


def test_hypervolume_hand_computed_2d():
    points = np.array([[1.0, 3.0], [2.0, 2.0], [3.0, 1.0], [3.5, 3.5]])
    assert hypervolume(points, np.array([4.0, 4.0])) == pytest.approx(6.0)
    assert hypervolume(np.array([[5.0, 0.0]]), np.array([4.0, 4.0])) == 0.0


def test_igd_plus_hand_computed_2d():
    reference = np.array([[1.0, 1.0], [6.0, 0.0]])
    assert igd_plus(np.array([[1.0, 2.0]]), reference) == pytest.approx(1.5)
    assert igd_plus(reference, reference) == 0.0


@settings(max_examples=40, deadline=None)
@given(arrays(np.float64, st.tuples(st.integers(1, 15), st.just(3)), elements=st.floats(0, 1)))
def test_hypervolume_matches_pymoo_in_3d(points):
    reference = np.full(3, 1.1)
    assert hypervolume(points, reference) == pytest.approx(
        HV(ref_point=reference)(points), abs=1e-9
    )


def test_score_of_the_reference_front_is_perfect():
    front = np.array([[30.0, 1.0, 0.0], [46.0, 0.0, 1.0], [78.0, 0.0, 0.0]])
    result = score(front, front)
    assert result.igd_plus == 0.0
    assert result.hv_ratio == pytest.approx(1.0)
    assert result.found_fraction == 1.0


def _run(seed: int):
    instance = conflict_instance()
    return run_nsga2(
        ReschedulingProblem(instance),
        PermutationFlagsVariation(instance.n_trains),
        NSGA2Config(population_size=20, max_evaluations=600),
        np.random.default_rng(seed),
    )


def test_same_seed_gives_the_same_population():
    first, second = _run(3), _run(3)
    np.testing.assert_array_equal(first.genomes, second.genomes)
    np.testing.assert_array_equal(first.evaluation.objectives, second.evaluation.objectives)


def test_nsga2_finds_the_exact_front_of_a_tiny_instance():
    population = _run(0)
    found = {tuple(p) for p in population.evaluation.objectives.astype(int).tolist()}
    exact = epsilon_constraint_front(conflict_instance(), time_limit_s=30.0)
    assert {tuple(p) for p in exact.front.objectives.tolist()} <= found


def test_nsga2_converges_on_zdt1():
    problem = Zdt("zdt1", dimensions=10)
    population = run_nsga2(
        problem,
        RealVariation(problem.lower, problem.upper),
        NSGA2Config(population_size=40, max_evaluations=4000),
        np.random.default_rng(1),
    )
    f1 = np.linspace(0, 1, 200)
    true_front = np.column_stack([f1, 1 - np.sqrt(f1)])
    assert igd_plus(population.evaluation.objectives, true_front) < 0.05


def test_odd_population_is_rejected():
    with pytest.raises(ValueError, match="even"):
        NSGA2Config(population_size=5, max_evaluations=100)
