"""desk.py PROGRAM: values worked out by hand from the page (E3-b prices, E3-c names, E3-e rendering) for the new documents, compared with the record."""
import json, subprocess, sys
from pathlib import Path
N = Path(__file__).parent / "new-documents"
F = lambda k: ["formed", k]
def rec(name, o):
    raw = (N / (name + ".json")).read_bytes()[:-1]; d = json.loads(raw)
    p = subprocess.run([sys.argv[1], d["batch"] + "/" + d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=20)
    assert p.returncode == 0; return [json.loads(x) for x in p.stdout.decode().split("\n") if x]
def balances(name): return [(r["site"], tuple(r["settled"])) for r in rec(name, "ordinary") if r["kind"] == "private-event"]
# every event with what is left after it, by hand
def left(grant, steps):
    w, c = grant; out = []
    for site, a, b in steps: w -= a; c -= b; out.append((site, (w, c)))
    return out
want = {}
want["one-formed-value-twice-in-a-tuple-a-case-and-a-call"] = left((99, 99), [("d.entry",1,0),("d.s1",1,0),("d.s2",1,0),("d.s",24,2),("d.t1",1,0),("d.t2",1,0),("d.c1",1,0),("d.c2",1,0),("d.c",1,0),
    ("f.z1",1,0),("f.z2",1,0),("f.z3",1,0),("f.z",10,4),("f.y",3,2),("d.t",9,4)]), "⟨2,2,a.0(⟨2,2,2⟩)⟩", [9, 4]
want["branch-variables-outlive-their-subjects"] = left((99, 99), [("d.entry",1,0),("d.x1",1,0),("d.x2",1,0),("d.xv",24,2),("d.xs",4,2),("d.xb",1,0),("d.y1",1,0),("d.yv",3,2),("d.ys",3,2),("d.yb",1,0),
    ("d.z1",1,0),("d.zv",3,2),("d.zs",3,2),("d.zb",1,0),("d.r",8,4)]), "⟨2,a.0(1),⟨1⟩⟩", [8, 4]
call = lambda k: [("d.a%d"%k,1,0),("d.c%d"%k,1,0),("f.s1",1,0),("f.s2",1,0),("f.s",24,2),("f.c1",1,0),("f.c",3,2),("f.u1",1,0),("f.u",3,2),("f.t",8,4)]
want["a-tuple-dies-with-the-get-or-length-that-takes-it"] = left((400, 99), [("d.entry",1,0)] + call(0)+[("d.i0",1,0),("d.g0",3,0)] + call(1)+[("d.i1",1,0),("d.g1",3,0)] + call(2)+[("d.i2",1,0),("d.g2",4,0)]
    + call(3)+[("d.i3",1,0),("d.g3",4,0)] + call(4)+[("d.l",3,2),("d.r",13,6)]), "⟨2,a.0(1),⟨1⟩,option.0(⟨⟩),3⟩", [13, 6]
want["four-heads-fail-and-a-self-call-starts-at-the-first-again"] = left((99, 99), [("d.entry",1,0),("d.t1",1,0),("d.t",3,2),("d.s",3,2),("d.k1",1,0),("d.k2",1,0),("d.o",1,0),("d.k4",1,0),("d.k",1,0),
    ("f.g1",1,0),("f.g2",1,0),("f.g3",1,0),("f.g5",1,0),("f.g4",3,2),("f.g",1,0),("f.y1",1,0),("f.y2",1,0),("f.y3",1,0),("f.y",7,4)]), "⟨⟨1⟩,option.0(⟨⟩),a.0(a.0(a.1(1)))⟩", [1, 0]
bad = 0
def check(what, a, b):
    global bad
    if a != b: bad += 1
    print("agrees" if a == b else "DIFFERS", what, "" if a == b else (a, b))
for name, (events, result, debit) in want.items():
    check(name + ": the order of %d events and the balance after each" % len(events), balances(name), events)
    p = rec(name, "linked-exact")[-1]["projection"]; check(name + ": result, debit and rest of the sample", (p["result"], p["selected_debit"]), (result, debit))
    sel = json.loads((N / (name + ".json")).read_bytes())["selection"]; check(name + ": available", tuple(p["available"]), dict(events)[sel[0] + "." + sel[1]])
def publications(name): return {(r["site"], r["visit"]): f["publication"]["reference"] for r in rec(name, "ordinary") if r["kind"] == "private-event" for f in r["fragments"] if f["phase"] == "Commit" and "reference" in f.get("publication", {})}
p = publications("one-formed-value-twice-in-a-tuple-a-case-and-a-call"); check("names 1", [p[x, 1] for x in ("d.s", "d.t1", "d.t2", "f.z3", "f.z", "f.y", "d.t")], [F(1), F(1), F(1), F(1), F(2), F(3), F(4)])
p = publications("branch-variables-outlive-their-subjects"); check("names 2", [p[x, 1] for x in ("d.xv", "d.xs", "d.xb", "d.yv", "d.ys", "d.yb", "d.zv", "d.zs", "d.zb", "d.r")], [F(1), F(2), F(1), F(3), F(4), F(3), F(5), F(6), F(5), F(7)])
p = publications("a-tuple-dies-with-the-get-or-length-that-takes-it"); check("names 3", [p[x] for x in (("d.g0", 1), ("d.g1", 1), ("d.g2", 1), ("d.g3", 1), ("d.l", 1), ("d.r", 1), ("f.t", 5))], [F(1), F(6), F(11), ["builtin", "none"], F(21), F(22), F(20)])
R = [r for r in rec("four-heads-fail-and-a-self-call-starts-at-the-first-again", "ordinary") if r.get("transition") == "rule-selection"]
check("four heads: activations and call ordinals", [(r["activation"], r["callee_activation"], r["call_commit_ordinal"], r["visit"]) for r in R], [(1, 2, 9, 1), (2, 3, 15, 1)])
check("four heads: rejected", [[(x["rule"], x["failing_position"], x["failure"]["payload_depth"], x["failure"]["reason"], [b["binder"] for b in x["discarded_bindings"]]) for x in r["rejected"]] for r in R],
      [[(0, 4, 0, "different-tag", ["f.r0.u", "f.r0.v", "f.r0.w"]), (1, 2, 0, "different-tag", ["f.r1.u"]), (2, 3, 1, "non-case", ["f.r2.u", "f.r2.v"]), (3, 4, 2, "non-empty-payload", ["f.r3.u", "f.r3.v", "f.r3.w"])], []])
b = lambda x: (x["binder"], x["parameter_position"], x["payload_depth"], x["reference"], x["argument_paid_event"]["commit_ordinal"], x["bound_at_prefix"], x["activation"], "argument_origin" in x)
N0 = ["builtin", "none"]
check("four heads: substitutions", [(r["selected"]["rule"], r["selected"]["body"]["site"], [b(x) for x in r["selected"]["substitution"]]) for r in R],
      [(4, "f.g", [("f.r4.u", 1, 0, F(2), 5, 9, 2, False), ("f.r4.v", 2, 0, F(2), 6, 9, 2, False), ("f.r4.w", 3, 0, N0, 7, 9, 2, True), ("f.r4.z", 4, 0, "c", 8, 9, 2, False)]),
       (0, "f.y", [("f.r0.u", 1, 1, F(1), 10, 15, 3, False), ("f.r0.v", 2, 0, F(2), 11, 15, 3, False), ("f.r0.w", 3, 0, N0, 12, 15, 3, False), ("f.r0.z", 4, 1, "c", 14, 15, 3, False)])])
n = "a-failure-after-two-rejected-heads-names-three-arguments"
check(n, balances(n), left((99, 99), [("d.entry",1,0),("d.x1",1,0),("d.x2",1,0),("d.x3",1,0),("d.x",1,0)]))
r = rec(n, "linked-exact"); check(n + ": failure", r[-1]["projection"]["failure"], {"held": [], "payload": {"arguments": [1, "a.1(1)", 2], "definition": "f"}})
check(n + ": line", (r[-2]["selection"], r[-2]["failure"], [(x["rule"], x["failing_position"], x["failure"]) for x in r[-2]["rejected"]]), ("unmatched", {"argument_references": ["n", "c", "m"], "definition": "f", "held": []},
      [(0, 2, {"expected": ["a", 2, 0], "observed": ["a", 2, 1], "payload_depth": 0, "reason": "different-tag"}), (1, 3, {"payload_depth": 0, "reason": "non-case"})]))
check(n + ": accesses by argument", [(a["failure_argument"], a["access"]) for a in r[-1]["private_projection_accesses"]], [(1, "natural-payload"), (2, "construction-header"), (2, "construction-slot"), (2, "natural-payload"), (3, "natural-payload")])
n = "report-a-head-that-is-too-short"
for o in ("ordinary", "linked-exact"): check(n + " " + o, rec(n, o), [{"batch": "e3", "start": "short", "observer": o, "kind": "pre-entry", "report": {"category": "admission", "cause": "rule-head-arity", "detail": "rule-head-arity", "phase": "pre-entry",
      "subject": {"kind": "program", "program": "P"}, "locus": {"kind": "rule-head", "definition": "f", "rule": 1}, "expected": 2, "observed": 1}}])
n = "a-ruled-call-stopped-after-its-commit-writes-no-rule-line"; r = rec(n, "linked-exact")
check(n, [(x["kind"], x.get("site"), x.get("settled")) for x in r], [("private-event", "main.entry", [99, 30]), ("private-event", "main.x1", [98, 30]), ("private-event", "main.c", [97, 30]), ("public-projection", None, None)])
s = r[2]["terminal"]; check(n + ": terminal", (sorted(s), s["stop"], s["commit"]["commit_ordinal"]), (["commit", "stop"], {"after": "commit", "cause": "review-stop", "committed_pair": [3, 0], "committed_prefix": 3, "definition": "main", "occurrence": "c", "outstanding_at_stop": [0, 0], "phase": "HostStop", "scheduled_stage": "after_commit", "site": "main.c", "visit": 1}, 3))
check(n + ": projection", r[3]["projection"], {"available": [97, 30], "later_readable_state": {}, "public_actions": [], "selected_debit": [1, 0], "stop": {"cause": "review-stop"}})
print(bad, "differ"); sys.exit(bool(bad))
