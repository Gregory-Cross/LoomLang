"""Rival B, Pell: the shelf program 10-pell-least-solution with its product replaced. Every call of mul in the original has two naturals
(checked by isnat, or built from them), so any exact product keeps every answer; only the price changes.
New mul: the smaller factor y drives; powers of two up to y are listed, then from the top: double the sum, add x where y has the digit."""
import json, os, copy
from loomkit import program
from rivals import less, call, get, NONE
lit = lambda v: ("lit", v)
HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = "./w/examples/10-pell-least-solution/program.json"
MUL = {
 "mul": (["a", "b"], less("a", "b", call("mpw", "b", "a", 1, lit(())), call("mpw", "a", "b", 1, lit(())))),
 "mpw": (["x", "y", "q", "L"], less("y", "q", call("mdn", get("L", 0), get("L", 1), "x", "y", 0), call("mpw", "x", "y", ("add", "q", "q"), ("tup", "q", "L")))),
 "mdn": [([NONE, "l", "x", "y", "s"], "s"), (["q", "l", "x", "y", "s"], less("y", "q", call("mdn", get("l", 0), get("l", 1), "x", "y", ("add", "s", "s")), call("mdn", get("l", 0), get("l", 1), "x", ("sub", "y", "q"), ("add", ("add", "s", "s"), "x"))))]}
def build(mul=MUL, twice=True):
    doc = json.load(open(ORIG)); new = program(mul, dict(doc["declarations"]), entry="mul")
    have = {json.dumps(v): k for k, v in doc["pool"].items()}; ren = {}
    for k, v in new["pool"].items():          # rows in order: children come first
        v = v if type(v) is int else ["tuple", [ren[x] for x in v[1]]] if v[0] == "tuple" else v[:4] + [ren[v[4]]]
        j = json.dumps(v)
        if j not in have: lab = f"m{k}"; doc["pool"][lab] = v; have[j] = lab
        ren[k] = have[j]
    defs = doc["program"]["definitions"]; del defs["ladder"]; del defs["mul"]
    for n, d in new["program"]["definitions"].items():
        for s, r in d["sites"].items():
            if r[0] == "literal": r[1] = ren[r[1]]
        defs[n] = d
    if twice:   # finish: add(mul(p,p), mul(p,p)) and add(mul(p,q), mul(p,q)) -> twice(mul(…)): the same product once
        f = defs["finish"]["sites"]
        for k, r in list(f.items()):
            if k in f and r[0] == "prim" and r[1] == "add" and all(f[x][0] == "call" and f[x][1] == "mul" for x in r[2]):
                a, b = r[2]; assert [f[x] for x in f[a][2]] == [f[x] for x in f[b][2]]
                for x in f[b][2] + [b]: del f[x]
                f[k] = ["call", "twice", [a]]
        defs["twice"] = {"parameters": ["v"], "root": "t0", "sites": {"t0": ["prim", "add", ["t1", "t1"]], "t1": ["local", "twice.v"]}}
    return doc
def adapt(i):
    q, e = i["data"]["question"], i["data"]["evidence"]
    return (q["d"], q["x"], q["y"], 0, e["a0"], tuple(tuple(r) for r in e["period"]))
if __name__ == "__main__":
    json.dump(build(), open(os.path.join(HERE, "b.json"), "w"), separators=(",", ":"))
