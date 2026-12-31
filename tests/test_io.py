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


def test_written_bytes_are_compact_with_unix_line_ends(tmp_path):
    p = problem_from_dict(json.loads(LINE))
    assert problem_to_dict(p) == json.loads(LINE)
    write_problems(tmp_path / "x.jsonl", [p, p])
    assert (tmp_path / "x.jsonl").read_bytes() == (LINE + "\n" + LINE + "\n").encode("utf-8")


def test_a_file_can_be_rewritten_from_its_own_reader(tmp_path):
    path = tmp_path / "x.jsonl"
    path.write_text(LINE + "\n" + LINE + "\n", encoding="utf-8")
    write_problems(path, read_problems(path))
    assert len(list(read_problems(path))) == 2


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
        '{"id":"p","stock":[],"bundles":[]}',
        '{"id":"p","stock":{},"bundles":{}}',
        '{"id":null,"stock":{},"bundles":[]}',
        '{"id":"p","stock":{"a":2.5},"bundles":[]}',
        '{"id":"p","stock":{"a":true},"bundles":[]}',
        '{"id":"p","stock":{"a":1},"bundles":[{"id":"b","saving":12.5,"items":{"a":1}}]}',
        '{"id":"p","stock":{"a":1},"bundles":[{"id":"b","saving":NaN,"items":{"a":1}}]}',
        '{"id":"p","stock":{"a":1},"bundles":[{"id":7,"saving":1,"items":{"a":1}}]}',
        '{"id":"p","stock":{"a":1},"bundles":[{"id":"b","saving":1,"items":[["a",1]]}]}',
        '{"id":"p","stock":{"a":1},"bundles":["b"]}',
    ],
)
def test_invalid_problem_names_its_line(tmp_path, line):
    (tmp_path / "x.jsonl").write_text(LINE + "\n\n" + line + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="line 3"):
        list(read_problems(tmp_path / "x.jsonl"))


def test_line_in_another_encoding_names_its_number(tmp_path):
    (tmp_path / "x.jsonl").write_bytes(
        LINE.encode("utf-8") + b"\n" + "\u0444".encode("cp1251") + b"\n"
    )
    with pytest.raises(ValueError, match="line 2"):
        list(read_problems(tmp_path / "x.jsonl"))
