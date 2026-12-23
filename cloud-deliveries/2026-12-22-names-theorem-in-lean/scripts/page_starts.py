#!/usr/bin/env python3
"""Collect the start documents that the repository itself holds for edition 3, one per line.

    page_starts.py OUT

They are the files of compiler/m2/editions/E3 (mixed, derived, gaps, prices), the offers in its
byte-cases.json, and reference/ocaml/a3b-program-starts.json. Added to them are two small families that no other source has:
NEST, a site that is reached again inside its own children, f(a.0(x)) = tuple(f(x)) and f(y) = y;
EMPTY, a rule with a childless constructor against a case that holds a *formed* empty tuple. A rule that
recognised the empty tuple by the name of the admitted one would go wrong there under the decided rule."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
E3 = ROOT / "compiler/m2/editions/E3"
text = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":"))
lines = [p.read_text(encoding="utf-8").strip() for d in ("mixed", "derived", "gaps", "prices") for p in sorted((E3 / d).glob("*.json"))]
cases = json.loads((E3 / "byte-cases.json").read_text(encoding="utf-8"))
lines += [text(t["offer"]) for t in cases["reports"] + cases["interruptions"]]
lines += [text(d) for d in json.loads((ROOT / "reference/ocaml/a3b-program-starts.json").read_text(encoding="utf-8"))]
nested = {"batch": "names", "context": {"admission": "A0", "admission_map": "M", "build": "B0",
    "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "NEST",
    "schedule": "no-external-interruption", "scope": "serial-root"},
    "pool": {"zero": 0, "one": ["case", "a", 1, 0, "zero"], "two": ["case", "a", 1, 0, "one"], "three": ["case", "a", 1, 0, "two"]},
    "admissions": {"h0": "three"}, "offered": ["h0"], "declarations": [["a", 1]],
    "program": {"entry": "main", "definitions": {
        "main": {"parameters": ["p"], "root": "r", "sites": {"r": ["call", "f", ["x"]], "x": ["local", "main.p"]}},
        "f": {"parameters": ["p"], "rules": [
            {"patterns": [["con", "a", 0, [["var", "x"]]]], "body": "t"}, {"patterns": [["var", "y"]], "body": "y"}],
            "sites": {"t": ["tuple", ["c"]], "c": ["call", "f", ["x"]], "x": ["local", "f.r0.x"], "y": ["local", "f.r1.y"]}}}},
    "selection": ["f", "t", 1], "builtin_pool": []}
for w in range(1, 24):
    lines.append(text({**nested, "start": f"NEST-W{w}", "grant": {"W": w, "C": 6}}))
for v in (1, 2, 3):
    for when in ("before-quote", "hold", "commit"):
        stop = {"selection": ["f", "t", v], "after": when, "cause": "timer"}
        lines.append(text({**nested, "start": f"NEST-{when}-{v}", "grant": {"W": 50, "C": 50},
                           "context": {**nested["context"], "schedule": stop}}))
empty = {**nested, "context": {**nested["context"], "program": "EMPTY"},
    "program": {"entry": "main", "definitions": {
        "main": {"parameters": ["p"], "root": "r", "sites": {"r": ["call", "f", ["c"]], "c": ["case", "a", 0, "t"], "t": ["tuple", []]}},
        "f": {"parameters": ["p"], "rules": [
            {"patterns": [["con", "a", 0, []]], "body": "one"}, {"patterns": [["var", "y"]], "body": "y"}],
            "sites": {"one": ["literal", "one"], "y": ["local", "f.r1.y"]}}}}, "selection": ["main", "t", 1]}
for w in range(1, 9):
    lines.append(text({**empty, "start": f"EMPTY-W{w}", "grant": {"W": w, "C": 6}}))
assert all("\n" not in l for l in lines)
Path(sys.argv[1]).write_text("\n".join(lines) + "\n", encoding="utf-8")
print(f"{len(lines)} starts")
