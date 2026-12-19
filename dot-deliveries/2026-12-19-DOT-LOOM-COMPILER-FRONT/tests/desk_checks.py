"""Two fixture transport controls using the pinned Python comparator; not an OCaml run."""
import ast
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
import sys


def load_fixture(path, item):
    for row in path.read_text(encoding="utf-8").splitlines():
        value = json.loads(row)
        if value["id"] == item:
            return value
    raise AssertionError(item)


def transport_data_files_binding(path):
    """Inspect the four-item data_files inventory in each probe wrapper."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    assigned = [n.value for n in ast.walk(tree) if isinstance(n, ast.keyword) and n.arg == "data_files"]
    assert len(assigned) == 1 and isinstance(assigned[0], ast.DictComp)
    generator, = assigned[0].generators
    assert isinstance(generator.iter, ast.Tuple)
    return [n.id if isinstance(n, ast.Name) else ast.unparse(n) for n in generator.iter.elts]


def main(repo, scratch):
    scratch.mkdir(exist_ok=False)
    module_spec = spec_from_file_location("sealed_natural_corpus", repo / "compiler/natural_corpus.py")
    module = module_from_spec(module_spec)
    module_spec.loader.exec_module(module)
    report = {}
    reader = load_fixture(repo / "compiler/fixtures/reader/cases.jsonl", "literal.zero")
    checker = load_fixture(repo / "compiler/fixtures/checker/cases.jsonl", "accept.identity")
    for lane, item, field in (("reader", reader, "text"), ("checker", checker, "source")):
        subject = item[field].encode("ascii")
        other = subject.replace(b"=", b"= ")
        assert subject != other and subject.split() != other.split()
        token_pattern = rb"[A-Za-z_][A-Za-z_0-9]*|[0-9]+|[\[\],=]"
        assert re.findall(token_pattern, subject) == re.findall(token_pattern, other)
        paths = transport_data_files_binding(repo / "compiler" / (lane + "_build.py"))
        assert paths == ["requests", "expected", "actual", "case / 'COMPARISON.json'"]
        report[lane + ".source-contrast"] = {
            "claim": "SOURCE metadata plus INFERENCE: whitespace-only source difference, not a native result",
            "fixture": item["id"], "written": subject.decode(), "alternate": other.decode(),
            "written_sha256": sha256(subject).hexdigest(), "alternate_sha256": sha256(other).hexdigest(),
            "selected_projection": item["expect"], "wrapper_data_files": paths,
        }

    # Literal expected rows selected independently of the Python comparator.
    one = b"read\tok|main[x]=0\n"
    two = b"check\tok|entry=0|0:main[x]=$0\n"
    expected = scratch / "expected.tsv"
    actual = scratch / "actual.tsv"
    expected.write_bytes(one + two)
    rows = [("read", "shape"), ("check", "shape")]
    cases = {
        "exact": (one + two, 0),
        "no-final-lf": (one + two[:-1], 0),
        "crlf": ((one + two).replace(b"\n", b"\r\n"), 0),
        "reordered-rows": (two + one, 0),
        "changed-answer": (one.replace(b"x]=0", b"x]=1") + two, 1),
    }
    for label, (raw, expected_exit) in cases.items():
        actual.write_bytes(raw)
        code, result = module.compare(rows, expected, actual)
        assert code == expected_exit
        report["comparison." + label] = {"claim": "SOURCE PYTHON RUN", "exit": code,
                                           "selected": result["selected"], "failed": result["failed"],
                                           "exact_bytes": raw == expected.read_bytes()}
    actual.write_bytes(one)
    try:
        module.compare(rows, expected, actual)
    except ValueError as fault:
        assert str(fault) == "selected, expected and actual names differ"
        report["comparison.missing-id"] = {"claim": "SOURCE PYTHON RUN", "refused": True}
    else:
        raise AssertionError("missing ID accepted")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
