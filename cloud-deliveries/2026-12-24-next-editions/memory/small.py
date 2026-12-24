"""Two small facts used in READ.md and on the owner page. usage: python3 small.py MODELS EVALUATOR_BUILD"""
import json, pathlib, subprocess, sys
sys.dont_write_bytecode = True; here = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(here))
import docs30 as D
src = (pathlib.Path(sys.argv[1]) / "alive.py").read_text(encoding="utf-8")
t = (here / "plant.py").read_text(encoding="utf-8"); s = {}; exec(t[t.index("WC = "):t.index("\ndef model(")], s)
def peak(doc, plant=None):
    m = src
    for old, new in (next(p[2] for p in s["P"] if p[0] == plant) if plant else []): m = m.replace(old, new)
    n = {"__name__": "m"}; exec(m, n); return n["Run"](doc).run().largest
B = D.Doc(); B.plain("main", ["x"], ("let", "t", D.T("x"), D.CALL("i", "x"))); B.plain(*D.ID); d = B.document("unread", 7, 10**6, 10**6, 10**6)
print("let t=<x> in i(x): draft", peak(d), "; unread names let go", peak(d, "unread"))
for r in D.build():
    if r["id"] in ("O8", "O6"):
        d = r["start"]; del d["grant"]["L"]; d["context"]["descriptors"]["profile"] = "a4-pair"; d["selection"] = ["main", {"O8": "shl0", "O6": "mul0"}[r["id"]], 1]
        b = json.dumps(d).encode(); p = subprocess.run([sys.argv[2] + "/evaluator", "next-editions/" + r["id"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
        e = [json.loads(x) for x in p.stdout.splitlines()]; print(r["id"], r["text"], "| edition 4 writes", [f["phase"] for f in [x for x in e if x["kind"] == "private-event"][-1]["fragments"]])
