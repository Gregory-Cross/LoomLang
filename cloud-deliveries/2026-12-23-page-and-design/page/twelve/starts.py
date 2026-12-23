import json
def doc(name, sites, x, lits={}, W=9999, C=99, sel=None, sched="no-external-interruption", defs={}, decl=[], pool={}):
    p = {"x": x, **lits, **pool}
    return {"admissions": {"h": "x"}, "batch": "R", "builtin_pool": [], "context": {"admission": "A", "admission_map": "M", "build": "B",
        "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": sched, "scope": "serial-root"},
        "declarations": decl, "grant": {"C": C, "W": W}, "offered": ["h"], "pool": p,
        "program": {"definitions": {"d": {"parameters": ["p"], "root": "r", "sites": sites}, **defs}, "entry": "d"}, "selection": sel or ["d", "r", 1], "start": name}
P, L = ["local", "d.p"], lambda k: ["literal", k]
op = lambda o, a="a", b="b": ["prim", o, [a, b]]
two = lambda o: {"r": op(o), "a": P, "b": L("y")}
hit = lambda s, v, a: {"selection": ["d", s, v], "after": a, "cause": "power"}
S = [
 doc("01-mul-zero", two("mul"), 0, {"y": 5}),
 doc("02-mul-no-room", {"t": op("mul"), "a": P, "b": L("y"), "r": ["tuple", ["b2", "t"]], "b2": L("y")}, 3, {"y": 6}, C=4),
 doc("03-div-computed-zero", {"r": op("divmod", "a", "s"), "a": P, "s": op("sub", "u", "u"), "u": L("y")}, 7, {"y": 5}, sel=["d", "u", 2]),
 doc("04-div-refused-work", two("divmod"), 200, {"y": 9}, W=100, C=8),
 doc("05-div-self-held", {"r": op("divmod", "a", "a"), "a": P}, 6, sched=hit("r", 1, "hold")),
 doc("06-shl-zero", two("shl"), 0, {"y": 3}, C=1),
 doc("07-shl-certified", two("shl"), 1, {"y": 9}, W=5, C=10),
 doc("08-shr-far-no-room", two("shr"), 5, {"y": 4}, C=0),
 doc("09-and-nothing-common", {"r": op("and", "q", "b"), "q": op("add", "a", "c"), "a": P, "c": L("z"), "b": L("y")}, 7, {"y": 7, "z": 1}, sel=["d", "q", 1]),
 doc("10-xor-refused-work", {"r": ["let", "a", "s"], "a": P, "s": op("xor", "v", "v"), "v": ["local", "d.r"]}, 13, W=20, C=2, sel=["d", "s", 1]),
 doc("11-compare-cut", {"r": ["case_of", "k", "order", [[1, "e"]], "f"], "k": op("compare", "m", "b"), "m": op("or", "a", "o"), "a": P, "o": L("z"), "b": L("y"),
      "e": ["local", "d.r.b0"], "f": P}, 9, {"y": 13, "z": 4}, sel=["d", "k", 1], sched=hit("k", 1, "commit")),
 doc("12-none-unmatched", {"r": ["call", "g", ["a", "c"]], "a": P, "c": op("shr", "n", "u"), "n": L("y"), "u": ["tuple", []]}, 2, {"y": 300},
      defs={"g": {"parameters": ["s", "t"], "rules": [{"patterns": [["var", "i"], ["con", "order", 0, []]], "body": "b"}, {"patterns": [["con", "option", 0, []], ["var", "i"]], "body": "c"}],
      "sites": {"b": ["local", "g.r0.i"], "c": ["local", "g.r1.i"]}}}),
]
with open("starts.jsonl", "w", encoding="utf-8") as f:
    for d in S: f.write(json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n")
