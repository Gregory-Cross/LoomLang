"""Sentences of the two last patches about stops that a start orders, tried on the evaluator. python3 order.py EVALUATOR
Each case says what the page asks; the program is small and written here."""
import json, subprocess, sys
def run(sites, root, sched, W=1000, C=100, defs=None, pool=None, decl=[], obs="linked-exact", sel=None):
    d = {"d": {"parameters": ["p"], "root": root, "sites": sites}}; d.update(defs or {})
    doc = {"batch": "B", "start": "s", "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "scope": "serial-root",
           "schedule": {"selection": sched[0], "after": sched[1], "cause": sched[2]} if sched else "no-external-interruption"}, "pool": pool or {"x": 13, "y": 3}, "admissions": {"h": "x"}, "offered": ["h"], "builtin_pool": [], "grant": {"W": W, "C": C},
           "declarations": decl, "program": {"entry": "d", "definitions": d}, "selection": sel or ["d", "n", 1]}
    raw = json.dumps(doc).encode(); r = subprocess.run([sys.argv[1], "B/s", obs, "program-stdin", str(len(raw))], input=raw, capture_output=True)
    return r.returncode, [json.loads(l) for l in r.stdout.splitlines()], r.stderr.decode()
bad = 0
def must(what, ok):
    global bad; bad += not ok; print("holds " if ok else "FAILS ", what)
kinds = lambda L: [x.get("transition", x["kind"]) for x in L]
two = {"a": ["local", "d.p"], "b": ["literal", "y"]}
for op in ("add", "sub", "mul", "divmod", "shl", "shr", "and", "or", "xor", "compare"):
    s = dict(two, n=["prim", op, ["a", "b"]]); at = ["d", "n", 1]
    x, L, _ = run(s, "n", (at, "commit", "memory guard")); e, p = L[-2], L[-1]["projection"]
    must(f"{op}: ordered stop at commit of the last event: paid, commit and stop side by side, no result, exit 0", x == 0 and set(e["terminal"]) == {"commit", "stop"} and p["stop"] == {"cause": "memory guard"} and "result" not in p and "failure" not in p and p["selected_debit"] == e["event_debit"] != [0, 0] and e["settled"] == p["available"])
    x, L, _ = run(s, "n", (at, "hold", "stack guard")); e = L[-2]; f = [q["phase"] for q in e["fragments"]]
    must(f"{op}: ordered stop at hold: FullHold, HostStop, Release, nothing paid; route kept only by add and sub", x == 0 and f[-3:] == ["FullHold", "HostStop", "Release"] and "Stage" not in f and e["event_debit"] == [0, 0] and e["settled"] == e["balances_before"] and e["primitive"]["route"] == {"add": "natural-add", "sub": "natural-sub"}.get(op, "unreached"))
    x, L, _ = run(s, "n", (at, "before-quote", "c"), W=3, C=0); e = L[-2]
    must(f"{op}: ordered stop before the quote comes before a refusal: no phase, three nulls, no primitive", x == 0 and e["fragments"] == [] and e["requested"] is e["deficits"] is e["attempted_debit"] is None and "primitive" not in e and e["pending_loops"] == e["pending_primitives"] == [] and L[-1]["projection"]["stop"] == {"cause": "c"})
    for after in ("hold", "commit"):
        x, L, _ = run(s, "n", (at, after, "c"), W=4, C=0); must(f"{op}: refused before the chosen {after}: the refusal ends the run", x == 0 and L[-1]["projection"]["stop"] == {"axis": "work"} and "after" not in L[-2]["terminal"]["stop"])
s = dict(two, n=["prim", "shl", ["b", "a"]]); big = {"x": 2 ** 40, "y": 3}
x, L, _ = run(s, "n", (["d", "n", 1], "before-quote", "c"), pool=big); must("shl whose stop would be certified: the stop before the quote comes first", x == 0 and L[-2]["fragments"] == [] and L[-1]["projection"]["stop"] == {"cause": "c"})
x, L, _ = run(s, "n", (["d", "n", 1], "hold", "c"), pool=big); must("the same with hold: the certified stop ends the run", x == 0 and L[-2]["fragments"][-1].get("work_certificate") is not None and L[-1]["projection"]["stop"] == {"axis": "work"})
rules = {"f": {"parameters": ["q"], "sites": {"r": ["literal", "y"]}, "rules": [{"patterns": [["con", "truth", 0, []]], "body": "r"}]}}
s = {"a": ["local", "d.p"], "n": ["call", "f", ["a"]]}
for sched, want in ((None, "failure"), ((["d", "n", 1], "commit", "c"), "stop"), ((["d", "n", 1], "hold", "c"), "stop"), ((["d", "n", 1], "before-quote", "c"), "stop")):
    x, L, err = run(s, "n", sched, defs=rules); p = L[-1]["projection"] if L else {}
    must(f"call that no rule fits, {sched[1] if sched else 'no stop'}: {want} alone, " + ("a" if sched is None else "no") + " rule-selection line", x == 0 and want in p and len({"result", "failure", "stop"} & set(p)) == 1 and ("rule-selection" in kinds(L)) == (sched is None))
x, L, _ = run(s, "n", (["d", "n", 1], "commit", "c"), W=2, defs=rules); must("call with rules refused for work: its rule-selection line stands, unreached", kinds(L)[-2:] == ["rule-selection", "public-projection"] and L[-2]["selection"] == "unreached" and L[-2]["phase"] == "WorkCheck")
# an open analysis whose subject is supplied by the very Commit at which the run stops
s = {"a": ["local", "d.p"], "b": ["literal", "y"], "m": ["prim", "compare", ["a", "b"]], "z": ["literal", "x"], "n": ["case_of", "m", "order", [], "z"]}
x, L, _ = run(s, "n", (["d", "m", 1], "commit", "c"), sel=["d", "m", 1]); must("stop at the Commit that supplies a subject: enter, no select, one cut after the event, then the projection", x == 0 and kinds(L)[-3:] == ["private-event", "analysis-subject-cut", "public-projection"] and "analysis-select" not in kinds(L) and L[-2]["stop"] == L[-3]["terminal"]["stop"])
for sched, what in (((["d", "m", 0], "hold", "c"), "visit 0"), ((["d", "n", 1], "hold", "c"), "a site without an event"), ((["d", "q", 1], "hold", "c"), "a site that isn't there"), ((["g", "m", 1], "hold", "c"), "a definition that isn't there")):
    x, L, err = run(s, "n", sched, sel=["d", "m", 1]); must(f"schedule at {what}: document error, exit 2, no line, a word of refusal", x == 2 and not L and any(q.startswith(("refused:", "program:", "document:", "reader:")) for q in err.split("\n")))
x, L, _ = run(s, "n", (["d", "m", 2], "hold", "c"), sel=["d", "m", 1]); must("a visit that never comes stops nothing", x == 0 and L[-1]["projection"].get("result") == 13)
x, L, _ = run(s, "n", (["d", "entry", 1], "before-quote", "c"), sel=["d", "m", 1]); must("a stop before the quote of the entry: its line and the projection", x == 0 and kinds(L) == ["private-event", "public-projection"] and L[0]["activation"] is None)
print("failed:", bad); sys.exit(bool(bad))
