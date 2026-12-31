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


def _mapping(value: object, what: str) -> Mapping:
    if not isinstance(value, Mapping):
        raise TypeError(f"{what} must be an object, got {type(value).__name__}")
    return value


def _text(value: object, what: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{what} must be a string, got {type(value).__name__}")
    return value


def problem_from_dict(data: Mapping) -> Problem:
    """Build a problem from parsed JSON. Raises ValueError when it is not one."""
    # The shapes are checked here: dict() in the model would accept a list of
    # pairs. The numbers are checked by the model itself.
    try:
        data = _mapping(data, "a problem")
        if not isinstance(data["bundles"], list):
            raise TypeError(f"'bundles' must be an array, got {type(data['bundles']).__name__}")
        bundles = [
            Bundle(
                _text(_mapping(b, "a bundle")["id"], "a bundle's 'id'"),
                b["saving"],
                _mapping(b["items"], "a bundle's 'items'"),
            )
            for b in data["bundles"]
        ]
        return Problem(
            _mapping(data["stock"], "'stock'"), bundles, _text(data.get("id", ""), "'id'")
        )
    except KeyError as error:
        raise ValueError(f"missing key {error.args[0]!r}") from error
    except TypeError as error:
        # One exception type for every way a line can fail to be a problem.
        raise ValueError(str(error)) from error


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
    # Bytes are decoded line by line, so that a line in another encoding is
    # reported with its number like any other bad line.
    with open(path, "rb") as file:
        for number, raw in enumerate(file, start=1):
            try:
                # "utf-8-sig" drops the byte order mark a file may start with.
                line = raw.decode("utf-8-sig" if number == 1 else "utf-8")
                if line.strip():
                    yield problem_from_dict(json.loads(line))
            except ValueError as error:  # covers bad UTF-8 and bad JSON too
                raise ValueError(f"{path}, line {number}: {error}") from error


def write_problems(path: str | Path, problems: Iterable[Problem]) -> None:
    """Write the problems, one compact JSON object per line."""
    # Every line is built before the file is opened: opening empties the file,
    # and `problems` may be a generator still reading from that same file.
    lines = [json.dumps(problem_to_dict(p), separators=(",", ":")) + "\n" for p in problems]
    # newline="\n" stops Windows from turning line ends into "\r\n".
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.writelines(lines)
