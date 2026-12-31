import json

import pytest

from bundle_solver import problem_from_dict, problem_to_dict, read_problems, write_problems

LINE = (
    '{"id":"p-0001","stock":{"i0":3,"i1":1},'
    '"bundles":[{"id":"b0","saving":1250,"items":{"i0":1,"i1":1}}]}'
)


def test_round_trip(tmp_path):
    p = problem_from_dict(json.loads(LINE))
    assert p.id == "p-0001" and p.bundles[0].saving == 1250
    write_problems(tmp_path / "x.jsonl", [p, p])
    assert list(read_problems(tmp_path / "x.jsonl")) == [p, p]


def test_written_line_is_the_compact_format():
    assert (
        json.dumps(problem_to_dict(problem_from_dict(json.loads(LINE))), separators=(",", ":"))
        == LINE
    )


def test_reads_bom_blank_lines_and_extra_keys(tmp_path):
    extra = LINE[:-1] + ',"source":"sampled","legacy":{"b0":1}}'
    (tmp_path / "x.jsonl").write_bytes(("\ufeff" + extra + "\n\n" + LINE + "\n").encode("utf-8"))
    assert len(list(read_problems(tmp_path / "x.jsonl"))) == 2


def test_bad_line_names_its_number(tmp_path):
    (tmp_path / "x.jsonl").write_text(LINE + "\nnot json\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 2"):
        list(read_problems(tmp_path / "x.jsonl"))


@pytest.mark.parametrize(
    "line",
    [
        '{"id":"p","bundles":[]}',  # no stock
        '{"id":"p","stock":{}}',  # no bundles
        '{"id":"p","stock":{"a":1},"bundles":[{"id":"b","saving":0,"items":{"a":1}}]}',
        "[1, 2]",  # valid JSON, not a problem
    ],
)
def test_invalid_problem_names_its_line(tmp_path, line):
    (tmp_path / "x.jsonl").write_text(LINE + "\n\n" + line + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 3"):
        list(read_problems(tmp_path / "x.jsonl"))
