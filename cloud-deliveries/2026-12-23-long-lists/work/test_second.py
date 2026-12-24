"""Own tests; the expected answers were worked out by hand from pages/."""
import json, re, subprocess, sys, os, copy, time
H = os.path.dirname(os.path.abspath(__file__))
def run(docs):
    r = subprocess.run([sys.executable, H + "/second.py"], input="".join(json.dumps(d) + "\n" for d in docs).encode(), capture_output=True)
    if r.stderr: print(r.stderr.decode()[-2000:])
    return [json.loads(l) for l in r.stdout.splitlines()]
def doc(sites, root="r", pool=None, inp="t", W=10**6, C=10**6, defs=None, sch="no-external-interruption", prof="x-put-pair", decl=()):
    D = {"m": {"parameters": ["inp"], "root": root, "sites": sites}}; D.update(defs or {})
    return {"admissions": {"h": inp}, "batch": "B", "start": "s", "builtin_pool": [], "declarations": list(decl),
      "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": prof}, "export": "b", "program": "P", "schedule": sch, "scope": "serial-root"},
      "grant": {"W": W, "C": C}, "offered": ["h"], "pool": pool or POOL, "program": {"definitions": D, "entry": "m"}, "selection": ["m", "r", 1]}
POOL = {"z": 0, "one": 1, "two": 2, "three": 3, "seven": 7, "t": ["tuple", ["seven", "two"]], "e": ["tuple", []]}
fails = 0
def eq(name, got, want):
    global fails
    ok = got == want; fails += not ok
    print("ok  " if ok else "FAIL", name, "" if ok else "\n got  %s\n want %s" % (json.dumps(got), json.dumps(want)))

ed = open(H + "/pages/EDITION.md", encoding="utf-8").read()
js = [json.loads(b) for b in re.findall(r"~~~json\n(.*?)\n~~~", ed, re.S)]
start, _, add, tup = js[-4:]
r = run([start])[0]; ev = r["events"]
for want, got in ((add, ev[6]), (tup, ev[7])):
    w = {k: want[k] for k in "activation event site visit balances_before requested deficits event_debit settled phase".split()}
    w["reference"] = want["fragments"][-1].get("publication", {}).get("reference")
    eq("E3-h " + want["event"], got, w)
eq("E3-h ends", (len(ev), r["projection"]), (8, {"later_readable_state": {}, "public_actions": [], "stop": {"axis": "construction"}}))

def P(i="one", v="three", t="t"):
    return {"r": ["put", "a", "b", "c"], "a": ["literal", t], "b": ["literal", i], "c": ["literal", v]}
pe = lambda o, n: {"definition": "m", "occurrence": o, "site": "m." + o, "visit": 1, "activation": 1, "commit_ordinal": n}
op = lambda k, o, ref: {"position": k, "reference": ref, "site": {"definition": "m", "occurrence": o, "site": "m." + o}, "paid_event": pe(o, k + 1)}
# inside: i=1, b=1, d=bits(2)=2, h(v)=2: w=4+2+5=11, c=1+6=7. Before it entry and 3 reads: 4 work.
hd = [{"access": "operand-header", "phase": "Quote", "position": 1, "reference": "t", "contribution": 1, "kind": "tuple"},
      {"access": "operand-header", "phase": "Quote", "position": 2, "reference": "one", "contribution": 1, "kind": "natural", "width": 1},
      {"access": "operand-header", "phase": "Quote", "position": 3, "reference": "three", "contribution": 2, "kind": "natural", "width": 2}]
quote = {"phase": "Quote", "requested": [11, None], "operand_headers": hd, "put_price": {"index_width": 1, "value_contribution": 2, "work": 11}}
def pos(W, C): return [quote, {"phase": "WorkCheck", "affordable": True}, {"phase": "WorkHold", "pair": [11, 0], "unreserved": [W, C]},
  {"phase": "PositionCheck", "tuple": "t", "index": "one", "arity": 2, "in_range": True, "construction": 7, "accesses": [{"access": "index-value", "phase": "PositionCheck", "position": 2, "reference": "one", "value": 1}]}]
pub = {"route": "inside", "header": {"kind": "tuple", "arity": 2}, "base": "t", "index": 1, "placed": "three", "reference": ["formed", 1], "accesses": []}
full = {"phase": "FullHold", "pair": [11, 7], "unreserved": [0, 0], "replaces": [11, 0]}
base = {"activation": 1, "event": "put", "site": "m.r", "visit": 1, "source": {"operands": [op(1, "a", "t"), op(2, "b", "one"), op(3, "c", "three")]}}
paid = dict(base, balances_before=[11, 7], requested=[11, 7], deficits=[0, 0], event_debit=[11, 7], settled=[0, 0], phase="Commit", reference=["formed", 1],
  fragments=pos(0, 7) + [full, dict(pub, phase="Stage"), {"phase": "Commit", "debit": [11, 7], "paid_event": pe("r", 5), "publication": pub}],
  holds_reached=[[11, 0], [11, 7]], holds_released=[], holds_consumed=[[11, 7]], committed_pair=[15, 7], committed_prefix_after=5, terminal={"commit": pe("r", 5)})
nob = dict(base, event_debit=[0, 0], reference=None, holds_consumed=[], committed_pair=[4, 0], committed_prefix_after=4)
sst = {"definition": "m", "occurrence": "r", "site": "m.r", "visit": 1}
short = lambda ax, ph: {"stop": dict(sst, axis=ax, phase=ph, limiting_scope="serial-root")}
workcut = dict(nob, balances_before=[10, 0], requested=[11, None], deficits=[1, None], settled=[10, 0], phase="WorkCheck", fragments=[quote, {"phase": "WorkCheck", "affordable": False}], holds_reached=[], holds_released=[], terminal=short("work", "WorkCheck"))
concut = dict(nob, balances_before=[11, 6], requested=[11, 7], deficits=[0, 1], settled=[11, 6], phase="ConstructionCheck", fragments=pos(0, 6) + [{"phase": "ConstructionCheck", "affordable": False, "deficit": 1}, {"phase": "Release", "pair": [11, 0]}], holds_reached=[[11, 0]], holds_released=[[11, 0]], terminal=short("construction", "ConstructionCheck"))
S = lambda a, o="r", n=1: {"selection": ["m", o, n], "after": a, "cause": "cut \"it\""}
hs = lambda a, n, p, out, **k: dict(sst, after=a, phase="HostStop", cause="cut \"it\"", committed_prefix=n, committed_pair=p, outstanding_at_stop=out, **k)
bq = dict(nob, balances_before=[11, 7], requested=None, deficits=None, settled=[11, 7], phase="HostStop", fragments=[], holds_reached=[], holds_released=[], pending_primitives=[], terminal={"stop": hs("before-quote", 4, [4, 0], [0, 0])})
hold = dict(nob, balances_before=[11, 7], requested=[11, 7], deficits=[0, 0], settled=[11, 7], phase="HostStop", fragments=pos(0, 7) + [full, {"phase": "HostStop", "after": "hold", "cause": "cut \"it\"", "outstanding": [11, 7]}, {"phase": "Release", "pair": [11, 7]}], holds_reached=[[11, 0], [11, 7]], holds_released=[[11, 7]], terminal={"stop": hs("hold", 4, [4, 0], [11, 7], scheduled_stage="after_full_hold")})
com = dict(paid, terminal={"commit": pe("r", 5), "stop": hs("commit", 5, [15, 7], [0, 0], scheduled_stage="after_commit")})
rs = run([doc(P(), W=15, C=7), doc(P(), W=14, C=0), doc(P(), W=15, C=6)] + [doc(P(), W=15, C=7, sch=S(a)) for a in ("before-quote", "hold", "commit")])
for n, g, w in zip("inside work-cut construction-cut before-quote hold commit".split(), rs, (paid, workcut, concut, bq, hold, com)): eq(n, g["events"][-1], w)
eq("projections", [{k: v for k, v in x["projection"].items() if k not in ("later_readable_state", "public_actions")} for x in rs],
   [{"result": "⟨7,3⟩"}, {"stop": {"axis": "work"}}, {"stop": {"axis": "construction"}}] + [{"stop": {"cause": "cut \"it\""}}] * 3)

# end (i=j=2, b=2,d=2: w=8+2+5=15,c=7); outside i=3 (bits 2<=bits(2)=2: read), i=7 (b=3>2: unread; w=12+2+5=19)
# j=0: i=0 is end (w=11,c=4: d=bits(1)=1), i=1 outside, read; wrong kinds: t=seven,i=t: 3+1+2+1=7; index a tuple: 1+1+2+1=5
def last(d): x = run([d])[0]; return x["events"][-1], x["projection"]["result"]
def brief(d):
    e, res = last(d); p = [f for f in e["fragments"] if f["phase"] == "PositionCheck"]; st = e["fragments"][-2]
    return e["event_debit"], res, st["route"], e["reference"], [(q["arity"], q["in_range"], q["construction"], len(q["accesses"])) for q in p]
N = "option.0(⟨⟩)"; bn = ["builtin", "none"]
eq("end", brief(doc(P("two"))), ([15, 7], "⟨7,2,3⟩", "end", ["formed", 1], [(2, True, 7, 1)]))
eq("outside read", brief(doc(P("three"))), ([15, 0], N, "out-of-range", bn, [(2, False, 0, 1)]))
eq("outside unread", brief(doc(P("seven"))), ([19, 0], N, "out-of-range", bn, [(2, False, 0, 0)]))
eq("empty end", brief(doc(P("z", t="e"))), ([11, 4], "⟨3⟩", "end", ["formed", 1], [(0, True, 4, 1)]))
eq("empty outside", brief(doc(P("one", t="e"))), ([11, 0], N, "out-of-range", bn, [(0, False, 0, 1)]))
eq("wrong subject", brief(doc(P("t", t="seven"))), ([7, 0], N, "wrong-kind", bn, []))
eq("wrong index", brief(doc(P("t"))), ([5, 0], N, "wrong-kind", bn, []))
e, _ = last(doc(P("t")))
eq("wrong kind line", (e["holds_reached"], e["holds_released"], e["fragments"][0]["requested"], "put_price" in e["fragments"][0], [f["phase"] for f in e["fragments"]], e["fragments"][2]),
   ([[5, 0]], [], [5, 0], False, ["Quote", "WorkCheck", "FullHold", "Stage", "Commit"], {"phase": "FullHold", "pair": [5, 0], "unreserved": [10**6 - 9, 10**6]}))
e = run([doc(P("t"), W=8)])[0]["events"][-1]
eq("wrong kind cut", (e["requested"], e["deficits"], e["phase"], e["holds_reached"]), ([5, 0], [1, 0], "WorkCheck", []))
# bare none as V, inside a let: origin, and an enclosing get/put with pending frames, a call in between
sites = {"r": ["get", "p", "i0"], "i0": ["literal", "z"],
 "p": ["put", "p1", "p2", "p3"], "p1": ["local", "m.inp"], "p2": ["literal", "z"], "p3": ["call", "f", ["q"]], "q": ["literal", "two"]}
f = {"f": {"parameters": ["y"], "root": "u", "sites": {"u": ["put", "a", "b", "c"], "a": ["literal", "t"], "b": ["literal", "one"],
  "c": ["let", "l", "k"], "l": ["literal", "one"], "k": ["case_of", "s", "truth", [], "w"], "s": ["local", "f.y"], "w": ["local", "f.c"]}}}
x = run([doc(sites, defs=f)])[0]; e, e2 = [a for a in x["events"] if a["event"] == "put"]
O = lambda o, v, a, n, d="m": {"definition": d, "occurrence": o, "site": d + "." + o, "visit": v, "activation": a, "commit_ordinal": n}
eq("bare none operand", e["source"]["operands"][2], {"position": 3, "reference": bn, "site": {"definition": "f", "occurrence": "c", "site": "f.c"},
   "origin": {"definition": "f", "occurrence": "k", "site": "f.k", "visit": 1, "activation": 2, "origin": "Q-CaseNone"}})
fr = lambda ev, o, k, ch, done: {"definition": "m", "occurrence": o, "site": "m." + o, "activation": 1, "position": k, "child": ch, "completed": done, "event": ev}
def cop(k, o, ref, n): return {"position": k, "reference": ref, "site": {"definition": "m", "occurrence": o, "site": "m." + o}, "paid_event": O(o, 1, 1, n)}
eq("pending", e["pending_primitives"], [fr("get", "r", 1, "p", []), fr("put", "p", 3, "p3", [cop(1, "p1", "t", 2), cop(2, "p2", ["canonical", "natural-zero"], 3)])])
eq("pending outer", e2["pending_primitives"], [fr("get", "r", 1, "p", [])])
eq("call pays", e2["source"]["operands"][2], cop(3, "p3", ["formed", 1], 5))
eq("nested result", x["projection"]["result"], "⟨7,%s⟩" % N)
# refusals
g = lambda sites, **k: run([doc(sites, **k)])[0]
q = P(); q["r"] = ["put", "a", "b", "b"]; del q["c"]; eq("equal children", g(q), {"refused": True})
eq("a3b", g(P(), prof="a3b-pair"), {"refused": True})
q = P(); q.update(a=["let", "l", "k"], l=["literal", "t"], k=["case_of", "s", "truth", [], "w"], s=["literal", "t"], w=["literal", "t"]); eq("B14 T", g(q), {"refused": True})
c = {"r": ["case", "a", 2, "x"], "x": ["local", "m.inp"]}
eq("undeclared", g(c), {"report": "undeclared-choice"}); eq("range", g(c, decl=[["a", 2]]), {"report": "case-number-out-of-range"})
eq("two grounds", g({"r": ["tuple", ["y", "w"]], "y": ["case", "a", 2, "x"], "x": ["local", "m.inp"], "w": ["case", "a", 2, "v"], "v": ["local", "m.inp"]}), {"refused": True})
eq("coverage", g({"r": ["case_of", "x", "order", [[1, "w"]], None], "x": ["local", "m.inp"], "w": ["local", "m.r.b0"]}), {"report": "incomplete-case-coverage"})
d = doc(P()); del d["grant"]["C"]; eq("grant", run([d])[0], {"report": "missing-required-grant"})
eq("unmatched", g({"r": ["call", "g", ["x"]], "x": ["local", "m.inp"]}, defs={"g": {"parameters": ["p"], "rules": [{"patterns": [["con", "option", 1, []]], "body": "k"}], "sites": {"k": ["literal", "t"]}}})["projection"]["failure"], {"held": [], "payload": {"definition": "g", "arguments": ["⟨7,2⟩"]}})
# rows of edition 3, by the sheet; cuts of add and sub (possible widths)
A = dict(POOL, five=5, six=6)
def pr(o, a, b, **k):
    e = run([doc({"r": ["prim", o, ["a", "b"]], "a": ["literal", a], "b": ["literal", b]}, pool=A, **k)])[0]["events"][-1]
    return e["requested"], e["deficits"], e["phase"], e["settled"]
eq("5+2", pr("add", "five", "two", W=36, C=3), ([33, 3], [0, 0], "Commit", [0, 0]))
eq("5+2 work", pr("add", "five", "two", W=35, C=2), ([33, None], [1, None], "WorkCheck", [32, 2]))    # S {3,4}, D {1,2}
eq("5+2 work, roomy", pr("add", "five", "two", W=35, C=4), ([33, None], [1, 0], "WorkCheck", [32, 4]))
eq("5+6 work", pr("add", "five", "six", W=3, C=0)[1], [38, 4])   # 3+3+12+20=38, W left 0; S {4}
eq("2-5 work", pr("sub", "two", "five", W=3, C=0), ([31, 1], [31, 1], "WorkCheck", [0, 0]))   # 2+3+2+16+8, S {1}
eq("5-2 size", pr("sub", "five", "two", W=99, C=1), ([32, 2], [0, 1], "ConstructionCheck", [96, 1]))
eq("5<6", pr("compare", "five", "six", W=3, C=0), ([36, 2], [36, 2], "PairCheck", [0, 0]))
eq("7+t", pr("add", "seven", "t"), ([5, 0], [0, 0], "Commit", [10**6 - 8, 10**6]))
# numbers of the counter: an outside put takes none, a put of the member that stood there does; v = t itself
x = run([doc({"r": ["tuple", ["p", "q", "s"]], "p": P()["r"], "a": ["literal", "t"], "b": ["literal", "seven"], "c": ["literal", "two"],
  "q": ["put", "d", "e", "f"], "d": ["literal", "t"], "e": ["literal", "one"], "f": ["literal", "two"],
  "s": ["put", "g", "h", "i"], "g": ["literal", "t"], "h": ["literal", "two"], "i": ["literal", "t"]})])[0]
eq("counter", [e["reference"] for e in x["events"] if e["event"] in ("put", "tuple")], [bn, ["formed", 1], ["formed", 2], ["formed", 3]])
eq("t kept", x["projection"]["result"], "⟨%s,⟨7,2⟩,⟨7,2,⟨7,2⟩⟩⟩" % N)
# loops: put 0..n-1 by tail call, reverse order nested non-tail calls
N_ = 3000
step = lambda tail: {"g": {"parameters": ["n", "t"], "root": "k", "sites": {
  "k": ["case_of", "cmp", "order", [[1, "done"]], "go"], "cmp": ["prim", "compare", ["n1", "z1"]], "n1": ["local", "g.n"], "z1": ["literal", "z"], "done": ["local", "g.t"],
  **({"go": ["call", "g", ["n2", "p"]], "p": ["put", "pt", "pi", "pv"], "pt": ["local", "g.t"], "pi": ["length", "pl"], "pl": ["local", "g.t"], "pv": ["local", "g.n"]} if tail else
     {"go": ["tuple", ["c"]], "c": ["call", "g", ["n2", "pt"]], "pt": ["local", "g.t"]}),
  "n2": ["prim", "sub", ["n3", "o"]], "n3": ["local", "g.n"], "o": ["literal", "one"]}}}
m = {"r": ["call", "g", ["x", "y"]], "x": ["literal", "N"], "y": ["literal", "e"]}
P2 = dict(POOL, N=N_)
t0 = time.time()
x, y = run([doc(m, defs=step(True), pool=P2), doc(m, defs=step(False), pool=P2)])
eq("tail loop", x["projection"]["result"], "⟨" + ",".join(str(k) for k in range(N_, 0, -1)) + "⟩")
eq("deep calls", y["projection"]["result"], "⟨" * (N_) + "⟨⟩" + "⟩" * (N_))
print("%.1fs" % (time.time() - t0)); print("failures:", fails); sys.exit(bool(fails))
