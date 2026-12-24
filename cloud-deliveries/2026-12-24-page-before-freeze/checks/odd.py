"""Doubtful starts for part 5: what does the evaluator say?   odd.py EVALUATOR"""
import json, subprocess, sys
sys.path.insert(0, __file__.rsplit("/", 1)[0])
def doc(**k):
    d = {"batch": "B", "start": "s", "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
         "pool": {"q": 7}, "admissions": {"h": "q"}, "offered": ["h"], "builtin_pool": [], "grant": {"W": 10**6, "C": 10**6}, "declarations": [], "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "n", "sites": {"n": ["local", "d.p"]}}}}, "selection": ["d", "n", 1]}
    d.update(k); return d
def prog(sites, **defs): return {"entry": "d", "definitions": dict({"d": {"parameters": ["p"], "root": "n", "sites": sites}}, **defs)}
def go(d, o="ordinary"): b = d if isinstance(d, bytes) else json.dumps(d).encode(); r = subprocess.run([sys.argv[1], "B/s", o, "program-stdin", str(len(b))], input=b, capture_output=True); return r.returncode, [json.loads(x) for x in r.stdout.splitlines()], r.stderr.decode().strip()[:110]
def sched(sel, after, cause="why"): c = dict(doc()["context"]); c["schedule"] = dict(selection=sel, after=after, cause=cause); return c
if __name__ == "__main__":
    e = ["tuple", []]; F = {"e": e, "q": 7}
    T = [("two cases that differ in the count alone", doc(pool=dict(F, x=["case", "option", 2, 0, "e"], y=["case", "option", 3, 0, "e"]))), ("two cases that differ in the number alone", doc(pool=dict(F, x=["case", "option", 2, 0, "e"], y=["case", "option", 2, 1, "e"]))),
         ("7 in two spellings", doc(pool={"q": 7, "x": ["natural", 3, "111"]})), ("two empty tuples", doc(pool=dict(F, x=e))), ("unused case of an undeclared choice", doc(pool=dict(F, x=["case", "zz", 2, 0, "e"]))), ("pool number with a high 0", doc(pool={"q": 7, "x": ["natural", 2, "10"]})),
         ("schedule at a let", doc(program=prog({"n": ["let", "a", "b"], "a": ["local", "d.p"], "b": ["local", "d.n"]}), context=sched(["d", "n", 1], "hold"))), ("schedule at entry", doc(context=sched(["d", "entry", 1], "commit"))), ("schedule, visit 0", doc(context=sched(["d", "n", 0], "hold"))), ("schedule, visit 2 never comes", doc(context=sched(["d", "n", 2], "hold"))),
         ("schedule and a missing C", doc(grant={"W": 5}, context=sched(["d", "zz", 1], "hold"))), ("missing C alone", doc(grant={"W": 5})), ("missing both", doc(grant={})), ("a third member in grant", doc(grant={"W": 5, "C": 1, "D": 1})), ("selection visit 0", doc(selection=["d", "n", 0])),
         ("commit stop at the last event", doc(context=sched(["d", "n", 1], "commit"))), ("a call that no rule fits, stopped at commit", doc(program=prog({"n": ["call", "f", ["a"]], "a": ["local", "d.p"]}, f={"parameters": ["x"], "rules": []}), context=sched(["d", "n", 1], "commit"))),
         ("two choices under one name in declarations", doc(declarations=[["a", 2], ["a", 2]])), ("true as a value", json.dumps(doc()).replace('"declarations": []', '"declarations": true').encode()), ("offered twice", doc(offered=["h", "h"])), ("a zero-parameter ruled definition", doc(program=prog({"n": ["local", "d.p"]}, f={"parameters": [], "rules": [{"patterns": [], "body": "z"}], "sites": {"z": ["literal", "q"]}}))),
         ("sub 1-5, both ranges?", doc(pool={"q": 1, "y": 5}, program=prog({"n": ["prim", "sub", ["a", "b"]], "a": ["local", "d.p"], "b": ["literal", "y"]})))]
    for name, d in T:
        for o in ("ordinary", "linked-exact"):
            code, ls, err = go(d, o); last = ls[-1] if ls else None
            print(name, "|", o, "| exit", code, "|", len(ls), "lines |", (last.get("projection") or last.get("report", {}).get("cause")) if last else "", "|", err)
