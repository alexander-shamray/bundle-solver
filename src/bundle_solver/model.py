"""The problem, its solution, and the interface every solver implements."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol


def _require_int(value: object, what: str) -> None:
    # `type(value) is int` and not isinstance: True and False are ints to isinstance.
    if type(value) is not int:
        raise ValueError(f"{what} must be an integer, got {value!r}")


@dataclass(frozen=True)
class Bundle:
    """A set of items that yields a saving each time it is taken."""

    id: str
    saving: int
    items: Mapping[str, int]  # item id -> quantity one bundle uses

    def __post_init__(self) -> None:
        # A frozen dataclass blocks plain assignment, hence object.__setattr__.
        # The copy keeps later changes to the caller's dict out of the bundle.
        object.__setattr__(self, "items", dict(self.items))
        _require_int(self.saving, f"bundle {self.id!r}: saving")
        if self.saving <= 0:
            raise ValueError(f"bundle {self.id!r}: saving must be positive, got {self.saving}")
        if not self.items:
            raise ValueError(f"bundle {self.id!r}: must use at least one item")
        for item, quantity in self.items.items():
            _require_int(quantity, f"bundle {self.id!r}: quantity of {item!r}")
            if quantity <= 0:
                raise ValueError(
                    f"bundle {self.id!r}: quantity of {item!r} must be positive, got {quantity}"
                )


@dataclass(frozen=True)
class Problem:
    """A stock of items and the bundles that compete for it."""

    stock: Mapping[str, int]  # item id -> quantity available
    bundles: tuple[Bundle, ...]
    id: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "stock", dict(self.stock))
        object.__setattr__(self, "bundles", tuple(self.bundles))
        for item, quantity in self.stock.items():
            _require_int(quantity, f"stock of {item!r}")
            if quantity < 0:
                raise ValueError(f"stock of {item!r} must not be negative, got {quantity}")
        seen: set[str] = set()
        for bundle in self.bundles:
            if bundle.id in seen:
                raise ValueError(f"duplicate bundle id {bundle.id!r}")
            seen.add(bundle.id)
            for item in bundle.items:
                if item not in self.stock:
                    raise ValueError(f"bundle {bundle.id!r}: item {item!r} is not in the stock")


@dataclass(frozen=True)
class Solution:
    """How many times to take each bundle; bundles taken zero times are omitted."""

    counts: Mapping[str, int]  # bundle id -> count
    saving: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "counts", dict(self.counts))


class Solver(Protocol):
    """Anything with this `solve` method is a solver; no inheritance is needed."""

    def solve(self, problem: Problem) -> Solution: ...


def make_solution(problem: Problem, counts: Mapping[str, int]) -> Solution:
    """Build a solution from counts: drop the zeros and compute the saving."""
    savings = {bundle.id: bundle.saving for bundle in problem.bundles}
    taken = {bundle_id: count for bundle_id, count in counts.items() if count != 0}
    return Solution(taken, sum(savings[bundle_id] * count for bundle_id, count in taken.items()))


def is_feasible(problem: Problem, solution: Solution) -> bool:
    """Check that the solution fits the stock and states its own saving correctly."""
    bundles = {bundle.id: bundle for bundle in problem.bundles}
    used = dict.fromkeys(problem.stock, 0)
    saving = 0
    for bundle_id, count in solution.counts.items():
        if bundle_id not in bundles or count < 0:
            return False
        bundle = bundles[bundle_id]
        saving += bundle.saving * count
        for item, quantity in bundle.items.items():
            used[item] += quantity * count
    return saving == solution.saving and all(
        used[item] <= available for item, available in problem.stock.items()
    )


def max_count(problem: Problem, bundle: Bundle) -> int:
    """How many times the bundle fits into the full stock on its own."""
    return min(problem.stock[item] // quantity for item, quantity in bundle.items.items())
