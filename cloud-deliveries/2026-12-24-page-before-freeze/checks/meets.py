"""Table 3 by runs: two reasons to end at one event, in the evaluator and in a compiled program of edition 4.
    on_linux2.py meets.py NEW_FOLDER     with LOOM_TREE and LOOM_EVALUATOR, as guards.py"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, os.environ["LOOM_TREE"] + "/compiler/m2/development")
import a1_offer, a4_ends, a1_emit
EV = os.environ["LOOM_EVALUATOR"]; BIG = 2**80; FAR = 40_000_000
out = Path(sys.argv[1]); out.mkdir(); build, _ = a1_offer.workshop(out)
def long(W=BIG, C=BIG, stop=None):       # 1 shifted left by FAR: a result that is too long for both builds
    d = a4_ends.start("long", dict(r=["prim", "shl", ["a", "b"]], a=["literal", "one"], b=["literal", "far"]), "r", dict(x=2, one=1, far=FAR)); d["grant"] = dict(W=W, C=C)
    if stop: d["context"]["schedule"] = dict(selection=["d", "r", 1], after=stop, cause="why")
    return d
def deep(W=BIG, stop=None):              # d(x) = d(x)+1 : the 64th call inside finds 64 open ones. Each level pays call 1 and local 1, the entry 1
    d = a4_ends.start("deep", dict(s=["prim", "add", ["c", "k"]], c=["call", "d", ["u"]], k=["literal", "one"], u=["local", "d.x"]), "s", dict(x=2, one=1)); d["grant"] = dict(W=W, C=BIG)
    if stop: d["context"]["schedule"] = dict(selection=["d", "c", 64], after=stop, cause="why")
    return d
CASES = [("N, RW", long(W=2**25)), ("N, RC", long(C=5)), ("N, SQ", long(stop="before-quote")), ("N, SH", long(stop="hold")), ("N, SC", long(stop="commit")), ("N alone", long()),
         ("RT, RC", long(W=20, C=0)), ("RT, SQ", long(W=20, stop="before-quote")), ("RT, SH", long(W=20, stop="hold")), ("L, RW", deep(W=128)), ("L, SQ", deep(stop="before-quote")), ("L, SH", deep(stop="hold")), ("L, SC", deep(stop="commit")), ("L alone", deep())]
def end(code, text, err):
    lines = [json.loads(x) for x in text.splitlines()]; ev = [x for x in lines if x["kind"] == "private-event"]; last = ev[-1]; t = last["terminal"]; s = t.get("stop", {})
    how = "%s %s%s" % (last["event"], s.get("axis") or s.get("cause") or "committed", " after commit" if "commit" in t and s else "")
    if "work_certificate" in text.splitlines()[lines.index(last)]: how += ", certified"
    return "exit %s, last event %s of visit %s%s; %s" % (code, how, last["visit"], "" if lines[-1]["kind"] == "public-projection" else ", no projection", " | ".join(err.split("\n")[:2])[:110])
def one(case):
    name, d = case; raw = a1_offer.raw(d); p = build(name.replace(",", ""), d, "production", [])
    c = a1_offer.child(p, a1_emit.prepare(raw, "ordinary")[1]); a = "compiled: " + end(c[0], c[1], c[2].strip())
    if name in ("L alone", "L, SC"): return name, a, "evaluator: not run, the calls would not end before W does"
    r = subprocess.run([EV, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=50)
    return name, a, "evaluator: " + end(r.returncode, r.stdout.decode(), r.stderr.decode().strip())
with ThreadPoolExecutor(4) as pool:
    for r in pool.map(one, CASES): print("\n  ".join(r))
