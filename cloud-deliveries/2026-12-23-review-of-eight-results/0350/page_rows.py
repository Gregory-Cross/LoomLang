#!/usr/bin/env python3
"""Every row and note of QUICK-ERRORS.md, re-made here from its healthy start.
usage: python3 -I page_rows.py EVALUATOR HEALTHY_START_JSON [--plant]
--plant swaps two expectations, to see the check fail."""
import json, subprocess, sys
EV, raw = sys.argv[1], open(sys.argv[2], "rb").read()
def run(data, observer="ordinary", key=None):
    key = key or "E3/newcomer-00"
    p = subprocess.run([EV, key, observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=20)
    rows = [json.loads(l) for l in p.stdout.splitlines()]
    return p.returncode, p.stderr.decode().strip().removeprefix("program: ").removeprefix("start document: "), rows
def edit(*pairs):
    d = json.loads(raw)
    for path, value in pairs:
        at = d
        for k in path[:-1]: at = at[k]
        if value is None: at.pop(path[-1])
        else: at[path[-1]] = value
    return json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode()
def text(a, b):
    assert raw.count(a) == 1, a
    return raw.replace(a, b)
D = ("program", "definitions", "d"); G = b'"grant":{"C":200,"W":2000}'
ROWS = [  # name, bytes, observer, key, exit, text wanted in stderr or in the last record
 ("row 1", text(b'"grant"', b'"grnat"'), "ordinary", None, 2, "unknown member grnat at /grnat"),
 ("row 2", edit((("program",), None)), "ordinary", None, 2, "missing member program at /program"),
 ("row 2 parameters", edit((D+("parameters",), None)), "ordinary", None, 2, "missing member parameters at /program/definitions/d/parameters"),
 ("row 3", edit((("grant", "W"), "2000")), "ordinary", None, 2, "expected a natural at /grant/W"),
 ("row 4", edit((("grant", "W"), -1)), "ordinary", None, 2, "unexpected byte at byte {} (/grant/W)", b"-1", 0),
 ("row 5", text(b'"W":2000', b'"W":02000'), "ordinary", None, 2, "noncanonical natural at byte {} (/grant/W)", b"02000", 1),
 ("row 6", text(b'200,"W"', b'200"W"'), "ordinary", None, 2, "expected ',' or '}' at byte {} (/grant/C)", b'"W"', 0),
 ("row 7", text(G, G+b','+G), "ordinary", None, 2, "repeated member grant"),
 ("row 8", edit((("pool", "v2"), "2")), "ordinary", None, 2, "unknown pool entry form at /pool/v2"),
 ("row 9", edit((D+("sites", "n1", 1), "v9")), "ordinary", None, 2, "literal outside the pool at d.n1 at /program/definitions/d/sites/n1/1"),
 ("row 10", edit((("program", "entry"), "dd")), "ordinary", None, 2, "unknown definition dd at /program/entry"),
 ("extra comma", text(b'"W":2000}', b'"W":2000,}'), "ordinary", None, 2, "expected '\"' at byte"),
 ("root names no site", edit((D+("root",), "n9")), "ordinary", None, 2, "unknown site d.n9 at /program/definitions/d/sites/n9"),
 ("site form", edit((D+("sites", "n0", 0), "prmi")), "ordinary", None, 2, "unknown site form at"),
 ("primitive", edit((D+("sites", "n0", 1), "comprae")), "ordinary", None, 2, "unknown E3 primitive at"),
 ("unadmitted handle", edit((("offered",), ["h00"])), "ordinary", None, 0, '"cause": "unadmitted-handle"'),
 ("work 0", edit((("grant", "W"), 0)), "ordinary", None, 0, '"stop": {"axis": "work"}'),
 ("visit 0 ordinary", edit((("selection", 2), 0)), "ordinary", None, 0, '"result"'),
 ("visit 0 linked", edit((("selection", 2), 0)), "linked-exact", None, 0, '"cause": "visit-zero"'),
 ("site typo linked", edit((("selection", 1), "n00")), "linked-exact", None, 0, '"cause": "unknown-occurrence"'),
 ("visit 2 linked", edit((("selection", 2), 2)), "linked-exact", None, 0, '"selected_debit": [0, 0]'),
 ("key", raw, "ordinary", "newcomer", 2, "the key differs from the document's batch and start at argv[1]"),
 ("no root", edit((D+("root",), None)), "ordinary", None, 2, "definition d has either a root site or a list of rules at /program/definitions/d/root and /program/definitions/d/rules"),
 ("root and rules", edit((D+("rules",), [])), "ordinary", None, 2, "definition d has either a root site or a list of rules at"),
 # the same message from another slip: does the page's advice fit?
 ("other: site n1 left out, root right", edit((D+("sites", "n1"), None)), "ordinary", None, 2, "unknown site d.n1 at /program/definitions/d/sites/n1"),
 ("other: call of a missing definition", edit((D+("sites", "n0"), ["call", "f", ["n1"]]), (D+("sites", "n2"), None)), "ordinary", None, 2, "unknown definition f at /program/definitions/f"),
 ("other: decimal point", text(b'"C":200', b'"C":200.5'), "ordinary", None, 2, "expected ',' or '}' at byte {} (/grant/C)", b".5", 0),
 ("other: comma put in, as row 6 says", text(b'"C":200', b'"C":200,.5'), "ordinary", None, 2, "expected '\"' at byte {} (/grant)", b".5", 0),
 ("other: comma left out before a line break", text(b'200,"W"', b'200\n   "W"'), "ordinary", None, 2, "expected ',' or '}' at byte {} (/grant/C)", b'"W"', 0),
 ("other: profile misspelt", edit((("context", "descriptors", "profile"), "a3a")), "ordinary", None, 2, "missing member fixture_key at /fixture_key"),
 ("other: fixture_key put in, as row 2 says", edit((("context", "descriptors", "profile"), "a3a"), (("fixture_key",), "E3/newcomer-00")), "ordinary", None, 2, "the family or edition of the fixture key is missing or inconsistent at /fixture_key"),
 ("other: case_of on a3a-pair", edit((D+("sites", "n0"), ["case_of", "n1", "a", [], "n2"])), "ordinary", None, 0, "missing-operation-row"),
 ("other: undeclared choice in the pool, offered", edit((("pool", "x"), ["case", "b", 2, 0, "e"]), (("admissions", "h0"), "x")), "ordinary", None, 0, "choice-descriptor-outside-program"),
 ("other: false", edit((("pool", "v2"), False)), "ordinary", None, 2, "unexpected byte at byte"),
]
if "--plant" in sys.argv:
    a, b = ROWS[0], ROWS[1]; ROWS[0], ROWS[1] = (*a[:5], b[5]), (*b[:5], a[5])
bad = 0
for obs in ("ordinary", "linked-exact"):
    code, err, rows = run(raw, obs); assert code == 0 and rows[-1]["projection"]["result"] == "order.0(⟨⟩)"
for name, data, obs, key, want, piece, *where in ROWS:
    if where: piece = piece.replace("{}", str(data.index(where[0]) + where[1]))  # the offset is computed from the bytes
    code, err, rows = run(data, obs, key)
    end = json.dumps(rows[-1], ensure_ascii=False) if rows else ""
    ok = code == want and piece in (err if code else end) and bool(err) == bool(code)
    bad += not ok
    print("ok  " if ok else "FAIL", name, "| exit", code, "|", err or end[:60] + " … " + end[max(60, len(end)-420):])
print(len(ROWS), "runs,", bad, "not as the page or this check says"); sys.exit(bool(bad))
