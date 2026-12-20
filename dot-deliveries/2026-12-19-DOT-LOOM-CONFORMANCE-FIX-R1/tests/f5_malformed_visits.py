"""Desk regression: 0080 vs 0090, no ordinary subject launch.

Run with the pinned checkout and explicit 0080 and R1 checker file paths.
"""
import argparse
from copy import deepcopy
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


# Hand-derived: entry; first argument read, call, body; second argument
# read, call, body; outer call; read first outer parameter.
# The caller starts in activation 1, and each paid call opens a fresh one.
EVENTS = (
    ("d0", "entry", "entry", 1, None, 1),
    ("d0", "n3", "local", 1, 1, 1),
    ("d0", "n1", "call", 1, 1, 1),
    ("d2", "n0", "local", 1, 2, 2),
    ("d0", "n4", "local", 1, 1, 1),
    ("d0", "n2", "call", 1, 1, 1),
    ("d2", "n0", "local", 2, 3, 3),
    ("d0", "n0", "call", 1, 1, 1),
    ("d1", "n0", "local", 1, 4, 4),
)
CASES = {"CV1b": 2, "CVmiss": 3}
PUBLIC = {"later_readable_state": {}, "public_actions": [], "result": 2}


def commit_rows(name, mark, observer):
    rows = []
    for ordinal, (definition, site, event, visit, activation, paid_activation) in enumerate(EVENTS, 1):
        identity = {"definition": definition, "occurrence": site,
                    "site": f"{definition}.{site}", "visit": visit,
                    "activation": activation}
        rows.append(dict(identity, kind="private-event", batch="B3", start=name,
                         event=event, phase="Commit", observer=observer,
                         start_context={"selection": ["d2", "n0", mark]},
                         terminal={"commit": dict(identity, activation=paid_activation,
                                                 commit_ordinal=ordinal)}))
    return rows


def read_module(label, filename, frozen):
    spec = spec_from_file_location(label, filename)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    module.FROZEN = frozen
    return module


def encode(rows):
    return b"".join((json.dumps(r, separators=(",", ":")) + "\n").encode() for r in rows)


def check_linked_mate(name, mark, root):
    raw = (root / "streams" / (name + "-linked-exact.jsonl")).read_bytes()
    seen = [json.loads(line) for line in raw.splitlines()]
    expected = commit_rows(name, mark, "linked-exact")
    assert len(seen) == len(expected) + 1
    for actual, row in zip(seen, expected):
        for key, value in row.items():
            if key == "start_context":
                assert actual[key]["selection"] == value["selection"]
            else:
                assert type(actual[key]) is type(value) and actual[key] == value, (name, key)
    last = seen[-1]
    assert (last["observer"], last["batch"], last["start"], last["kind"]) == (
        "linked-exact", "B3", name, "public-projection")
    assert {k: last["projection"][k] for k in PUBLIC} == PUBLIC
    print(f"SOURCE {name}: tracked linked-exact mate {sha256(raw).hexdigest()}; "
          "two d2.n0 commits (visit, activation, ordinal) = (1, 2, 4), (2, 3, 7)")


def expect_refusal(run, name, start, raw):
    try:
        run(name, start, raw, b"", 0)
    except ValueError as err:
        assert str(err) == "private event contrast lacks the two expected d2.n0 commits", err
    else:
        raise AssertionError(f"{name}: accepted distorted commit evidence")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("old", type=Path)
    parser.add_argument("r1", type=Path)
    args = parser.parse_args()
    frozen = args.checkout / "compiler/m2/frozen/A1/batch-B"
    old = read_module("ordinary_0080", args.old, frozen)
    r1 = read_module("ordinary_0090", args.r1, frozen)
    for name, mark in CASES.items():
        check_linked_mate(name, mark, frozen)
        _, start = r1.fixture(name)
        assert start["selection"] == ["d2", "n0", mark]
        records = commit_rows(name, mark, "ordinary")
        records.append({"kind": "public-projection", "batch": "B3", "start": name,
                        "observer": "ordinary", "projection": PUBLIC})
        assert old.check_capture(name, start, encode(records), b"", 0) == PUBLIC
        assert r1.check_capture(name, start, encode(records), b"", 0) == PUBLIC
        print(f"SOURCE {name}: old and R1 accept synthetic intact ordinary capture")
        plants = (
            ("null row activation", lambda row: row.update(activation=None)),
            ("missing terminal", lambda row: row.pop("terminal")),
            ("missing terminal.commit", lambda row: row.update(terminal={})),
            ("null terminal.commit", lambda row: row.update(terminal={"commit": None})),
            ("boolean row visit", lambda row: row.update(visit=True)),
            ("fractional-form row visit", lambda row: row.update(visit=1.0)),
            ("wrong activation coherently in both places",
             lambda row: (row.update(activation=8), row["terminal"]["commit"].update(activation=8))),
            ("nested boolean visit", lambda row: row["terminal"]["commit"].update(visit=True)),
            ("nested integral-form float ordinal", lambda row: row["terminal"]["commit"].update(commit_ordinal=4.0)),
            ("wrong nested site", lambda row: row["terminal"]["commit"].update(site="d0.n0")),
            ("wrong nested definition", lambda row: row["terminal"]["commit"].update(definition="d0")),
            ("wrong nested occurrence", lambda row: row["terminal"]["commit"].update(occurrence="n1")),
            ("missing ordinal", lambda row: row["terminal"]["commit"].pop("commit_ordinal")),
            ("wrong ordinal", lambda row: row["terminal"]["commit"].update(commit_ordinal=5)),
        )
        for label, mutate in plants:
            changed = deepcopy(records)
            mutate(changed[3])
            raw = encode(changed)
            assert old.check_capture(name, start, raw, b"", 0) == PUBLIC, (name, label)
            expect_refusal(r1.check_capture, name, start, raw)
            print(f"SOURCE {name}: {label}: 0080 false accept; R1 refused")
    print("SOURCE desk checks: 2 intact and 28 malformed captures; no native launch.")


if __name__ == "__main__":
    main()
