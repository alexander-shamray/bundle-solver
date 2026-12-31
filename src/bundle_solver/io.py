"""Problems as JSON Lines: one problem per line, UTF-8.

    {"id": "p-0001", "stock": {"i0": 3, "i1": 1},
     "bundles": [{"id": "b0", "saving": 1250, "items": {"i0": 1, "i1": 1}}]}

Keys this module does not know are ignored on reading, so a file that
carries extra fields still loads.
"""

import json
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path

from bundle_solver.model import Bundle, Problem


def problem_from_dict(data: Mapping) -> Problem:
    """Build a problem from parsed JSON. Raises ValueError when it is not one."""
    try:
        bundles = [Bundle(b["id"], b["saving"], b["items"]) for b in data["bundles"]]
        return Problem(data["stock"], bundles, data.get("id", ""))
    except KeyError as error:
        raise ValueError(f"missing key {error.args[0]!r}") from error
    except (TypeError, AttributeError) as error:
        # Wrong shapes: a list where an object is expected, a string for a number.
        raise ValueError(f"not a problem: {error}") from error


def problem_to_dict(problem: Problem) -> dict:
    """The inverse of problem_from_dict, ready for json.dumps."""
    return {
        "id": problem.id,
        "stock": dict(problem.stock),
        "bundles": [
            {"id": b.id, "saving": b.saving, "items": dict(b.items)} for b in problem.bundles
        ],
    }


def read_problems(path: str | Path) -> Iterator[Problem]:
    """Yield the problems of a file one by one; blank lines are skipped.

    A bad line raises ValueError naming the file and the line number.
    """
    # "utf-8-sig" reads plain UTF-8 too and drops a byte order mark if present.
    with open(path, encoding="utf-8-sig") as file:
        for number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                yield problem_from_dict(json.loads(line))
            except ValueError as error:  # json.JSONDecodeError is a ValueError
                raise ValueError(f"{path}, line {number}: {error}") from error


def write_problems(path: str | Path, problems: Iterable[Problem]) -> None:
    """Write the problems, one compact JSON object per line."""
    # newline="\n" stops Windows from turning line ends into "\r\n".
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.writelines(
            json.dumps(problem_to_dict(problem), separators=(",", ":")) + "\n"
            for problem in problems
        )
