"""Wrong records that leave with the check in place: eight short runs, the first wrong value of each beside the evaluator's.

usage: python3 -B silent.py REPOSITORY EVALUATOR TOOLS SHIM SCRATCH"""
import json, pathlib, sys
import widths as K
repo, exe, tools, shim, scratch = sys.argv[1:]
T = K.tools(tools); C = T.Compiler(repo, shim, pathlib.Path(scratch) / "silent")
SET = "    e->request.c=width;\n"; WIDE = [(K.RUNTIME, SET, "    ++width;\n" + SET)]
HOLD = dict(selection=["d", "n0", 1], after="hold", cause="timer")
END = "    return add ? q->m+carry : (carry ? 1 : width);\n"
def first(a, b, path=""):
    """The first place where two values differ."""
    if type(a) is type(b) and isinstance(a, dict):
        for k in sorted(a.keys() | b.keys()):
            if a.get(k) != b.get(k): return first(a.get(k), b.get(k), path + "/" + k)
    if type(a) is type(b) and isinstance(a, list) and len(a) == len(b):
        for i, (u, v) in enumerate(zip(a, b)):
            if u != v: return first(u, v, path + "/%d" % i)
    return "%s: %s, the evaluator %s" % (path, json.dumps(a)[:90], json.dumps(b)[:90])
for name, doc, edits in (
    ("no fault", K.pair("add", 5, 1, c=3), []),
    ("a width too high, enough construction", K.pair("add", 5, 1), WIDE),
    ("a width too high, exactly enough construction", K.pair("add", 5, 1, c=3), WIDE),
    ("a width too high, a held stop", K.pair("add", 5, 1, schedule=HOLD), WIDE),
    ("a width too low, one construction less than asked", K.pair("add", 7, 1, c=2), [(K.NAT, END, END.replace("+carry", ""))]),
    ("the scan reads only one word, the width is right", K.pair("sub", 1 << 64, 1 << 64), [(K.NAT, "i<q->m;++i) {\n        unsigned a", "i<q->m && i<32;++i) {\n        unsigned a")]),
    ("the lower bound in a work refusal", K.pair("add", 5, 5, w=8, c=0), [(K.NAT, "q->lo=(a==b && a>1) ? m+1 : m;", "q->lo=m;")]),
    ("both measures count 33 bits as 34", K.pair("add", (1 << 32) - 1, 1), [(K.M1, "*out = (n->count - 1) * 32 + bits;", "*out = (n->count - 1) * 32 + bits; if (*out==33) *out=34;"),
                                                                         (K.NAT, END, END.replace("q->m+carry", "(q->m+carry==33 ? 34 : q->m+carry)"))])):
    raw = K.text(doc); a = T.run(C.build(raw, edits=tuple(edits) + (K.CHECK,)), C.wire(raw, "ordinary")); r = K.reference(exe, raw, "ordinary")
    rows, want = ([json.loads(x) for x in t.splitlines()] for t in (a[1], r[1]))
    d = next((first(u, v) for u, v in zip(rows, want) if u != v), "no wrong record")
    print("%-50s exit %d %-28r records %d of %d | %s" % (name, a[0], a[2].strip(), len(rows), len(want), d))
