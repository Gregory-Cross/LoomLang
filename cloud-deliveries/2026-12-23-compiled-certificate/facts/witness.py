"""Starts by hand for faults that neither bank sees, and for facts at a limit."""
import json, sys
import docs, rig, faults
BASE = json.loads(docs.contributor()[0])


def start(name, definitions, W=10**6, C=10**6, pool=None, profile="a3b-pair", selection=("d", "entry", 1), schedule=None):
    d = json.loads(json.dumps(BASE))
    d.update(batch="E3", start=name, grant=dict(W=W, C=C), selection=list(selection), declarations=[])
    if pool: d["pool"] = pool; d["admissions"] = {"h0": list(pool)[0]}
    d["context"]["descriptors"]["profile"] = profile
    if schedule: d["context"]["schedule"] = schedule
    d["program"] = dict(entry="d", definitions=definitions)
    return rig.raw(d)


def one(sites, root="n0", p="p"): return dict(parameters=[p], root=root, sites=sites)


def deep(W):  # d = f(p), f(x) = f(x) + 1: each frame pays a read and a call
    return start("deep", dict(d=one({"n0": ["call", "f", ["n1"]], "n1": ["local", "d.p"]}),
                              f=one({"n0": ["prim", "add", ["n1", "n3"]], "n1": ["call", "f", ["n2"]], "n2": ["local", "f.x"], "n3": ["literal", "v1"]}, p="x")), W=W)


def tup(W, C): return start("tup", dict(d=one({"n0": ["tuple", ["n1"]], "n1": ["local", "d.p"]})), W=W, C=C, profile="a3a-pair")


if __name__ == "__main__":
    print("deep, no fault, by grant:", {W: [f for *_, f in rig.compare(deep(W), modes=("production",))[0]][:1] for W in (123, 124, 125, 126, 127, 128, 129, 130, 131)})
    print("deep, fault 4:", {W: [f[:60] for *_, f in rig.compare(deep(W), modes=("production",), edits=faults.edits(4))[0]][:1] for W in (123, 124, 125, 126, 127, 128)})
    print("tuple W=2 C=0, no fault:", rig.compare(tup(2, 0))[0], "fault 12:", rig.compare(tup(2, 0), modes=("production",), edits=faults.edits(12))[0])
    get = start("get", dict(d=one({"n0": ["get", "n1", "n4"], "n1": ["tuple", ["n2", "n3"]], "n2": ["local", "d.p"], "n3": ["literal", "b"], "n4": ["literal", "one"]})),
                pool=dict(a=2, b=3, one=1), profile="a3a-pair")
    carry = start("carry", dict(d=one({"n0": ["prim", "add", ["n1", "n2"]], "n1": ["local", "d.p"], "n2": ["literal", "one"]})), pool=dict(a=2**32 - 1, one=1), profile="a3a-pair")
    for name, data, k in (("get index 1 of 2", get, 15), ("2^32-1 plus 1", carry, 17), ("2^32-1 plus 1", carry, 16)):
        print(name, "no fault:", rig.compare(data)[0], "| fault", k, ":", rig.compare(data, modes=("production",), edits=faults.edits(k))[0])
