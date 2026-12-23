"""Makes stream_compare_test.json from starts and the evaluator.  TREE=.. EV=.. python3 -B keep.py picked.json OUT"""
import json, sys
from hashlib import sha256
import feed
picked = json.load(open(sys.argv[1]))
names = [("after a commit", None), ("after a commit, in a subject", "commit-formed-cut"), ("after a ruled call", "commit-ruled-call"), ("no head fits", "unmatched"),
         ("no head fits, in a subject", "unmatched-open"), ("a report", "report")]
base = json.loads(picked["report"])
starts = []
for name, key in names:
    d = json.loads(picked[key]) if key else dict(base, start="Commit", grant=dict(W=3, C=0), context=dict(base["context"], schedule=dict(selection=["d", "n0", 1], after="commit", cause="timer")))
    starts.append((name, d))
def four(name, op, y, x=45, **more):
    c = dict(base["context"], descriptors=dict(base["context"]["descriptors"], profile="a4-pair"), program="P4")
    d = dict(base, start=name, context=c, declarations=[], builtin_pool=[], grant=dict(W=2000, C=50), selection=["d", "r", 1], pool=dict(x=x, y=y), admissions=dict(h0="x"),
             program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=dict(r=["prim", op, ["a", "b"]], a=["local", "d.p"], b=["literal", "y"])))))
    d.update(more); return d
starts += [("45 divided by 6", four("Div", "divmod", 6)), ("7 divided by 0", four("Zero", "divmod", 0, 7)), ("6 divided by 45", four("Short", "divmod", 45, 6)), ("45 times 6", four("Mul", "mul", 6))]
c = four("Commit4", "divmod", 6)
starts.append(("a division stopped after its commit", dict(c, context=dict(c["context"], schedule=dict(selection=["d", "r", 1], after="commit", cause="timer")))))
starts.append(("a division in an arm", four("Arm", "divmod", 6, declarations=[["a", 1]], pool=dict(n=45, y=6, x=["case", "a", 1, 0, "n"]), program=dict(entry="d", definitions=dict(d=dict(
    parameters=["p"], root="s", sites=dict(s=["case_of", "u", "a", [[0, "r"]], None], u=["local", "d.p"], r=["prim", "divmod", ["a", "b"]], a=["local", "d.s.b0"], b=["literal", "y"])))))))
rows = []
for name, d in starts:
    raw = feed.a1_emit.written(d)
    code, out, err = feed.evaluated(raw, "ordinary")
    assert code == 0, (name, err)
    records = [json.loads(x) for x in out.splitlines()]
    context = next((r["start_context"] for r in records if "start_context" in r), None)
    for r in records:
        if "start_context" in r:
            assert r["start_context"] == context
            r["start_context"] = None
    last = records[-1]
    ends = "report" if last["kind"] == "pre-entry" else next(iter({"result", "stop", "failure"} & set(last["projection"])))
    rows.append(dict(name=name, ends=ends, observer="ordinary", sha256=sha256(out).hexdigest(), start=json.loads(raw), context=context, records=records))
with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as f:
    f.write("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + "\n]\n")
print(len(rows), [r["ends"] for r in rows])
