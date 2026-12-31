"""The oracle: tries every combination of counts that fits the stock.

It is deliberately the dumbest possible solver, with no shortcut that could
hide a mistake, so the other solvers can be checked against it. The price is
time: the work multiplies with every bundle, so it is for small problems only.
"""

from bundle_solver.model import Problem, Solution, make_solution


class BruteForceSolver:
    """Exact by exhaustion. Usable up to roughly ten bundles."""

    def solve(self, problem: Problem) -> Solution:
        bundles = problem.bundles
        remaining = dict(problem.stock)  # what is left after the bundles taken so far
        counts = [0] * len(bundles)  # the combination being tried
        best_saving = 0
        best_counts = list(counts)

        def try_from(index: int, saving: int) -> None:
            """Try every count of bundle `index`, and below it of all later bundles."""
            nonlocal best_saving, best_counts
            if index == len(bundles):
                if saving > best_saving:
                    best_saving = saving
                    best_counts = list(counts)
                return
            bundle = bundles[index]
            fits = min(remaining[item] // quantity for item, quantity in bundle.items.items())
            for count in range(fits + 1):
                counts[index] = count
                for item, quantity in bundle.items.items():
                    remaining[item] -= quantity * count
                try_from(index + 1, saving + bundle.saving * count)
                for item, quantity in bundle.items.items():
                    remaining[item] += quantity * count
            counts[index] = 0

        try_from(0, 0)
        return make_solution(
            problem, {bundle.id: count for bundle, count in zip(bundles, best_counts, strict=True)}
        )
