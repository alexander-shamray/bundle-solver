"""Hand-written problems with a known optimum, shared by every solver's tests."""

from bundle_solver import Bundle, Problem

# (name, problem, optimal saving)
CASES: list[tuple[str, Problem, int]] = [
    ("empty", Problem({}, []), 0),
    ("nothing_fits", Problem({"a": 1}, [Bundle("b0", 5, {"a": 2})]), 0),
    ("one_bundle_twice", Problem({"a": 5}, [Bundle("b0", 10, {"a": 2})]), 20),
    (
        "compete_for_item",
        Problem(
            {"a": 1, "b": 1, "c": 1},
            [Bundle("b0", 10, {"a": 1, "b": 1}), Bundle("b1", 7, {"b": 1, "c": 1})],
        ),
        10,
    ),
    (
        # Taking the largest saving first uses both "a" and blocks two bundles worth 12.
        "greedy_by_saving_is_wrong",
        Problem(
            {"a": 2, "b": 1, "c": 1},
            [
                Bundle("big", 10, {"a": 2}),
                Bundle("l", 6, {"a": 1, "b": 1}),
                Bundle("r", 6, {"a": 1, "c": 1}),
            ],
        ),
        12,
    ),
    (
        # "two" saves more per item (2.5 against 2.33) but leaves one "a" unused.
        "greedy_by_density_is_wrong",
        Problem({"a": 3}, [Bundle("two", 5, {"a": 2}), Bundle("three", 7, {"a": 3})]),
        7,
    ),
    (
        # x=2, y=3: 2*4 + 3*5.
        "mixed_counts",
        Problem({"a": 7, "b": 3}, [Bundle("x", 4, {"a": 2}), Bundle("y", 5, {"a": 1, "b": 1})]),
        23,
    ),
]
