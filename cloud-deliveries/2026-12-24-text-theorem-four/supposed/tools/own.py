"""Five programs for nextruns.py with what the edition's set has nowhere or rarely: calls and analyses as arguments of a call, get past position 0,
heads that take a value apart, a loop. usage: own.py FOLDER"""
import json, sys
from pathlib import Path
import walks
def doc(definitions, pool, x):
    d = walks.document({}, "r", {}, x); d["pool"].update(pool); d["program"]["definitions"] = definitions; d["selection"] = ["main", "entry", 1]; return d
con = lambda j, *p: ["con", "option", j, [*p]]
f = dict(parameters=["q"], root="r", sites=dict(r=["prim", "add", ["a", "b"]], a=["local", "f.q"], b=["literal", "two"]))
P = dict(e=["tuple", []], two=2, t=["tuple", ["two", "e", "big"]], big=2**70)
OWN = dict(
    twice=doc(dict(main=dict(parameters=["x"], root="r", sites=dict(r=["call", "f", ["c"]], c=["call", "f", ["a"]], a=["local", "main.x"])), f=f), P, 5),
    nested=doc(dict(main=dict(parameters=["x"], root="r", sites=dict(r=["call", "g", ["c", "d", "k"]], c=["call", "f", ["a"]], a=["local", "main.x"], d=["call", "f", ["i"]], i=["call", "f", ["l"]], l=["literal", "big"],
                    k=["let", "m", "n"], m=["literal", "two"], n=["call", "f", ["o"]], o=["local", "main.k"])),
                    f=f, g=dict(parameters=["p", "q", "s"], root="r", sites=dict(r=["tuple", ["a", "b", "c"]], a=["local", "g.p"], b=["local", "g.q"], c=["local", "g.s"]))), P, 5),
    none=doc(dict(main=dict(parameters=["x"], root="r", sites=dict(r=["call", "g", ["c", "d"]], c=["case_of", "s", "option", [[0, "u"], [1, "v"]], None], s=["local", "main.x"], u=["literal", "two"], v=["local", "main.c.b1"],
                    d=["get", "t", "i"], t=["literal", "t"], i=["literal", "two"])),
                  g=dict(parameters=["p", "q"], root="r", sites=dict(r=["length", "w"], w=["tuple", ["a", "b"]], a=["local", "g.p"], b=["local", "g.q"]))), P, 7),
    heads=doc(dict(main=dict(parameters=["x"], root="r", sites=dict(r=["call", "h", ["c", "a"]], c=["case", "option", 1, "i"], i=["case", "option", 1, "l"], l=["literal", "big"], a=["local", "main.x"])),
                   h=dict(parameters=["p", "q"], rules=[dict(patterns=[con(0, ["var", "y"]), ["var", "z"]], body="m"), dict(patterns=[con(1, con(1, ["var", "y"])), ["var", "z"]], body="n"), dict(patterns=[["var", "u"], ["var", "v"]], body="o")],
                          sites=dict(m=["local", "h.r0.y"], n=["tuple", ["n1", "n2"]], n1=["local", "h.r1.y"], n2=["local", "h.r1.z"], o=["call", "h", ["o1", "o2"]], o1=["case", "option", 1, "o3"], o3=["local", "h.r2.v"], o2=["local", "h.r2.u"]))), P, ["case", "option", 2, 1, "two"]),
    loop=doc(dict(main=dict(parameters=["x"], root="r", sites=dict(r=["tuple", ["c"]], c=["call", "g", ["a", "b"]], a=["local", "main.x"], b=["literal", "two"])),
                  g=dict(parameters=["n", "s"], root="r", sites=dict(r=["case_of", "c", "order", [[0, "u"], [1, "v"], [2, "w"]], None], c=["prim", "compare", ["c1", "c2"]], c1=["local", "g.n"], c2=["literal", "two"], u=["local", "g.s"], v=["local", "g.r.b1"],
                         w=["call", "g", ["w1", "w2"]], w1=["prim", "sub", ["w3", "w4"]], w3=["local", "g.n"], w4=["literal", "two"], w2=["prim", "add", ["w5", "w6"]], w5=["local", "g.s"], w6=["local", "g.n"]))), P, 7))
if __name__ == "__main__":
    at = Path(sys.argv[1]); at.mkdir(exist_ok=True)
    for n, d in OWN.items(): (at / (n + ".json")).write_text(json.dumps(d))
