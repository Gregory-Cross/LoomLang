"""Writes new-documents/: one small document for each fault that the author's set doesn't see. python3 -B new_documents.py FOLDER"""
import json, sys
from pathlib import Path

def doc(definitions, pool, offered="i", selection=("d", "entry", 1), grant=(1000, 1000), schedule="no-external-interruption", declarations=(), builtin=(), profile="a3b-pair", entry="d"):
    return dict(batch="v", start="1", context=dict(admission="a", admission_map="m", build="b", descriptors=dict(canonical="K0", hash="H0", profile=profile),
                export="b", program="p", schedule=schedule, scope="serial-root"), pool=pool, admissions=dict(h=offered), offered=["h"], grant=dict(W=grant[0], C=grant[1]),
                declarations=[list(x) for x in declarations], program=dict(entry=entry, definitions=definitions), selection=list(selection), builtin_pool=list(builtin))

def plain(root, parameters=("p",), **sites):
    return dict(parameters=list(parameters), root=root, sites=sites)

P = ["local", "d.p"]
D = {}
# E02: widths 2 and 2, nothing left for the work of the add
D["cut-of-work-in-add-of-width-two"] = doc(dict(d=plain("x", x=["prim", "add", ["a", "a"]], a=P)), dict(i=2), grant=(3, 5))
# E03: widths 3 and 1, so S = {2,3}
D["cut-of-work-in-sub-two-wider"] = doc(dict(d=plain("x", x=["prim", "sub", ["a", "b"]], a=P, b=["literal", "o"])), dict(i=4, o=1), grant=(3, 5))
# E06: stop before the quote of a site inside two primitives
D["stop-before-a-quote-inside-two-operations"] = doc(dict(d=plain("x", x=["prim", "add", ["y", "c"]], y=["prim", "sub", ["a", "b"]], a=P, b=P, c=P)), dict(i=1),
    schedule=dict(selection=["d", "a", 1], after="before-quote", cause="c"))
# E14: the first head has a variable and a constructor, so the second rule is live
rules = [dict(patterns=[["var", "x"], ["con", "option", 1, []]], body="a"), dict(patterns=[["var", "x"], ["var", "y"]], body="b")]
D["the-screen-passes-a-head-that-is-partly-a-variable"] = doc(dict(d=plain("c", c=["call", "f", ["u", "v"]], u=P, v=P),
    f=dict(parameters=["q", "r"], rules=rules, sites=dict(a=["local", "f.r0.x"], b=["length", "o"], o=["case_of", "s", "option", [], "e"], s=["local", "f.r1.x"], e=["local", "f.r1.y"]))), dict(i=1))
# E15: an argument whose analysis takes its else
D["an-argument-paid-in-an-else"] = doc(dict(d=plain("c", c=["call", "f", ["o"]], o=["case_of", "s", "option", [], "e"], s=["literal", "n"], e=P), f=plain("y", ("q",), y=["local", "f.q"])),
    dict(i=1, t=["tuple", []], n=["case", "option", 2, 0, "t"]))
# C01: 2^32 - 1; the smaller number has the larger low limb
D["sub-of-numbers-whose-low-parts-stand-the-other-way"] = doc(dict(d=plain("x", x=["prim", "sub", ["a", "b"]], a=P, b=["literal", "o"])), dict(i=1 << 33, o=(1 << 32) + 1))
# C06: the outer analysis o has visit 2 when the value of its subject comes from e, which runs then for the first time
D["an-origin-counts-the-visits-of-the-analysis"] = doc(dict(
    d=plain("t", t=["tuple", ["c", "k"]], c=["call", "f", ["w"]], w=P, k=["call", "f", ["m"]], m=["literal", "n"]),
    f=plain("z", ("q",), z=["tuple", ["o"]], o=["case_of", "s", "truth", [], "g"], g=["local", "f.q"], s=["case_of", "v", "option", [], "e"], v=["local", "f.q"], e=["local", "f.q"])),
    dict(i=1, t=["tuple", []], n=["case", "option", 2, 0, "t"]))
# C07: the initializer is a call, whose body commits after it
D["a-let-of-a-call-counts-all-commits"] = doc(dict(d=plain("l", l=["let", "c", "y"], c=["call", "f", ["a"]], a=P, y=["local", "d.l"]), f=plain("z", ("q",), z=["local", "f.q"])), dict(i=1))
# C08: a stop after the commit of a subject
D["stop-after-commit-in-a-subject"] = doc(dict(d=plain("o", o=["case_of", "s", "option", [], "e"], s=P, e=P)), dict(i=1), schedule=dict(selection=["d", "s", 1], after="commit", cause="c"))
# C10: both definitions have a site a
D["the-selection-names-a-definition-too"] = doc(dict(d=plain("c", c=["call", "f", ["a"]], a=P), f=plain("a", ("q",), a=["tuple", []])), dict(i=1), selection=("d", "a", 1))

if __name__ == "__main__":
    for name, d in D.items():
        Path(sys.argv[1], name + ".json").write_bytes((json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n").encode())
    d = json.dumps(doc(dict(d=plain("a", a=P)), dict(i=1)), ensure_ascii=False, separators=(",", ":")).encode()
    Path(sys.argv[1], "a-form-of-three-bytes-that-is-too-long.json").write_bytes(d.replace(b'"batch":"v"', b'"batch":"\xe0\x80\xaf"') + b"\n")
