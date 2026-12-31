import pytest

from bundle_solver import Bundle, Problem, Solution, is_feasible, make_solution, max_count


def test_bundle_rejects_bad_values():
    for kwargs in ({"saving": 0}, {"saving": -1}, {"items": {}}, {"items": {"a": 0}}):
        with pytest.raises(ValueError):
            Bundle(**{"id": "b", "saving": 1, "items": {"a": 1}} | kwargs)


def test_problem_rejects_unknown_item_duplicate_id_negative_stock():
    b = Bundle("b", 1, {"a": 1})
    with pytest.raises(ValueError):
        Problem({}, (b,))
    with pytest.raises(ValueError):
        Problem({"a": 1}, (b, b))
    with pytest.raises(ValueError):
        Problem({"a": -1}, (b,))


def test_zero_stock_is_valid_and_max_count_is_zero():
    b = Bundle("b", 1, {"a": 2})
    assert max_count(Problem({"a": 0}, (b,)), b) == 0
    assert max_count(Problem({"a": 5}, (b,)), b) == 2


def test_make_solution_and_feasibility():
    b = Bundle("b", 10, {"a": 2})
    p = Problem({"a": 5}, [b])
    assert isinstance(p.bundles, tuple)
    s = make_solution(p, {"b": 2})
    assert s == Solution({"b": 2}, 20) and is_feasible(p, s)
    assert make_solution(p, {"b": 0}) == Solution({}, 0)
    assert not is_feasible(p, Solution({"b": 3}, 30))
    assert not is_feasible(p, Solution({"b": 2}, 21))
    assert not is_feasible(p, Solution({"x": 1}, 0))
    assert not is_feasible(p, Solution({"b": -1}, -10))


@pytest.mark.parametrize("value", [2.0, 2.5, True, "2", None, float("nan")])
def test_savings_and_quantities_must_be_integers(value):
    with pytest.raises(ValueError, match="integer"):
        Bundle("b", value, {"a": 1})
    with pytest.raises(ValueError, match="integer"):
        Bundle("b", 1, {"a": value})
    with pytest.raises(ValueError, match="integer"):
        Problem({"a": value}, [])
