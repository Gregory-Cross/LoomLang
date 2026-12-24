"""depth.py: the limit of 64 frames when definitions that hand over also wait. f(n) waits for g inside an operand, g hands over to h, h to f, so there is one
more frame for each turn and two calls in each frame that add none. Run just below, at and above the limit; then the last frame itself hands over 500 times."""
import json, shutil
import rig
from edge import program

L = lambda s, n: {s: ["prim", "sub", [s + "a", s + "b"]], s + "a": ["local", n], s + "b": ["literal", "one"]}
T = lambda n: {"t": ["prim", "compare", ["ta", "tb"]], "ta": ["local", n], "tb": ["literal", "zero"]}


def deep(n, spin=0):
    d = program(0, 1)
    d["program"]["definitions"] = {
        "m": dict(parameters=["p"], root="r", sites={"r": ["call", "f", ["a"]], "a": ["local", "m.p"]}),
        "f": dict(parameters=["n"], root="r", sites={"r": ["case_of", "t", "order", [[2, "s"]], "e"], **T("f.n"), "s": ["prim", "add", ["c", "o"]], "o": ["literal", "one"], "c": ["call", "g", ["k"]], **L("k", "f.n"), "e": ["call", "u", ["z", "z2"]], "z": ["literal", "spin"], "z2": ["literal", "one"]}),
        "g": dict(parameters=["n"], root="r", sites={"r": ["call", "h", ["a", "b"]], "a": ["literal", "one"], "b": ["local", "g.n"]}),
        "h": dict(parameters=["x", "n"], root="l", sites={"l": ["let", "a", "r"], "a": ["local", "h.x"], "r": ["call", "f", ["b"]], "b": ["local", "h.n"]}),
        "u": dict(parameters=["n", "x"], root="r", sites={"r": ["case_of", "t", "order", [[2, "c"]], "e"], **T("u.n"), "c": ["call", "v", ["x", "k"]], "x": ["local", "u.x"], **L("k", "u.n"), "e": ["local", "u.x"]}),
        "v": dict(parameters=["x", "n"], root="r", sites={"r": ["call", "u", ["a", "b"]], "a": ["local", "v.n"], "b": ["local", "v.x"]})}
    d["program"]["definitions"]["u"]["sites"]["x"] = d["program"]["definitions"]["u"]["sites"].pop("x")
    for name in ("u", "h", "v"):                                                # a site may not have a parameter's name
        q = d["program"]["definitions"][name]
        q["parameters"] = ["val" if p == "x" else p for p in q["parameters"]]
        q["sites"] = {s: [x[0], x[1].replace(name + ".x", name + ".val")] if x[0] == "local" else x for s, x in q["sites"].items()}
    d["pool"] = dict(zero=0, one=1, **({} if n < 2 else {"in": n}), **({"spin": spin} if spin > 1 else {}))
    if spin == 0:
        d["program"]["definitions"]["f"]["sites"]["z"] = ["literal", "zero"]
    d["admissions"]["h"] = "in"
    return d


for n, spin in ((61, 0), (62, 0), (63, 0), (64, 0), (62, 500), (63, 500), (200, 0)):
    data = rig.raw(deep(n, spin)); at = rig.WORK / ("deep%d-%d" % (n, spin))
    program_ = rig.image(rig.units(data), at)
    out = {}
    for o in rig.OBSERVERS:
        ref, got = rig.reference(data, o), rig.run(program_, rig.wire(data, o))
        v = rig.verdict(ref, got)
        if v == "64 frames":                                                   # before the stop the record must be the evaluator's
            a, b = got[1].split(b"\n"), ref[1].split(b"\n")
            v += ", the lines before the stop " + ("equal" if a[:-3] == b[:len(a) - 3] and len(a) > 10 else "DIFFER")
        out[o] = v
    shutil.rmtree(at)
    print(json.dumps(dict(waiting=n, turns_in_the_last_frame=spin * 2, verdicts=out)), flush=True)
