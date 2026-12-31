"""Every exact solver must reach the known optimum of every hand-written case."""

import pytest
from cases import CASES

from bundle_solver import BruteForceSolver, Solution, Solver, is_feasible

# Later solvers are appended here and inherit all the tests of this module.
EXACT_SOLVERS: list[Solver] = [BruteForceSolver()]


@pytest.mark.parametrize("solver", EXACT_SOLVERS, ids=lambda s: type(s).__name__)
@pytest.mark.parametrize(("name", "problem", "optimum"), CASES, ids=[c[0] for c in CASES])
def test_hand_written_cases(solver, name, problem, optimum):
    solution = solver.solve(problem)
    assert is_feasible(problem, solution)
    assert solution.saving == optimum


@pytest.mark.parametrize("solver", EXACT_SOLVERS, ids=lambda s: type(s).__name__)
def test_nothing_to_take_is_the_empty_solution(solver):
    for name in ("empty", "nothing_fits"):
        problem = next(p for n, p, _ in CASES if n == name)
        assert solver.solve(problem) == Solution({}, 0)
