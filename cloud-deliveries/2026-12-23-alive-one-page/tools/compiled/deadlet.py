"""Is a let's value freed after its last use, or only when the let's body ends?"""
import rig, loops_kinds as K
from rig import lab, programs
turn = K.kinds["list"](1)["turn"]
T = ("turn", "x", ("tuple",))
for name, body in dict(one=("length", T), unused_let=("let", "a", T, ("length", T)), last_use_first=("let", "a", T, ("let", "b", ("length", "a"), ("length", T))),
                       closed_let=("let", "b", ("let", "a", T, ("length", "a")), ("length", T))).items():
    doc = programs.start(dict(main=(["x"], body), turn=turn), 1600, "dead"); r = rig.go(lab.image(lab.raw(doc)), doc)
    print(name, "exit", r["exit"], "heap", r["heap"], "rss", r["rss"], "K blocks", r["live"]["blocks_allocated"])
import calls as C
for n, d in (("chain(5)", programs.chain(5)), ("const", K.doc("const", 9)), ("dbl20", K.dbl(20))):
    t = C.lowered(lab.raw(d)); print(n, "cells", [(x.name, x.cells) for x in t[0]], "T", C.storage(t[0], t[1])["T"])
