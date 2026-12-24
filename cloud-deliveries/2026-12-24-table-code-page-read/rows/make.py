"""Writes program.json: the question of program 13 on edition 4, each row of G one number.

Input ⟨n, G, d⟩, no certificate. yes = code.0(⟨⟩): d is the least distance between different words of the code. PROPOSED.
The checks of the shape (matrix, vec, their loops, eq, le) are taken from the shelf's program unchanged."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
old = json.loads((ROOT / "examples/13-code-distance/program.json").read_text(encoding="utf-8"))
NUM = ["zero", "one", "two", "three"]

def sites(e, own, params, where=None):
    """A nested tuple into the shelf's flat form."""
    out = {}
    def go(e):
        k = f"s{len(out)}"; out[k] = None
        if isinstance(e, str): out[k] = ["local", f"{own}.{e}"]; assert e in params, e
        elif isinstance(e, int): out[k] = ["literal", NUM[e]]
        elif e[0] == "lit": out[k] = ["literal", e[1]]
        elif e[0] in ("add", "sub", "compare", "xor", "and"): out[k] = ["prim", e[0], [go(x) for x in e[1:]]]
        elif e[0] == "get": out[k] = ["get", go(e[1]), go(e[2])]
        elif e[0] == "len": out[k] = ["length", go(e[1])]
        elif e[0] == "tuple": out[k] = ["tuple", [go(x) for x in e[1:]]]
        elif e[0] == "order": out[k] = ["case_of", go(("compare", e[1], e[2])), "order", [[i, go(x)] for i, x in enumerate(e[3:])], None]
        elif e[0] == "if": out[k] = ["case_of", go(e[1]), "truth", [[1, go(e[2])], [0, go(e[3])]], None]
        else: out[k] = ["call", e[0], [go(x) for x in e[1:]]]
        return k
    root = go(e)
    return {"parameters": params, "sites": out, "root": root}

NO, YES = ("lit", "false"), ("lit", "yes")
new = {
 # the bits of a row, from place i on, behind the bits a: one number
 "pack": (["X", "n", "i", "a"], ("order", "i", "n", ("pack", "X", "n", ("add", "i", 1), ("add", ("add", "a", "a"), ("get", "X", "i"))), "a", "a")),
 # the rows from the i-th on, as numbers, in a chain of pairs
 "chain": (["G", "n", "m", "i"], ("order", "i", "m", ("tuple", ("pack", ("get", "G", "i"), "n", 0, 0), ("chain", "G", "n", "m", ("add", "i", 1))), 0, 0)),
 # a word x ≠ 0 against d ones: 0 it has fewer, 2 as many, hit more. x and x − 1 is x without its last one
 "ones": (["x", "left", "hit"], ("order", "left", 0, 0, "hit", ("last", ("and", "x", ("sub", "x", 1)), ("sub", "left", 1), "hit"))),
 "last": (["x", "left", "hit"], ("order", "x", 0, 0, ("order", "left", 0, 0, 2, 0), ("ones", "x", "left", "hit"))),
 # all words that x and sums of the k rows of g make; hit is 2 once a word had d ones, 1 before, 0 after a word that had fewer
 "span": (["g", "k", "x", "d", "hit"], ("order", "hit", 0, 0, 0, ("order", "k", 0, 0,
            ("order", "x", 0, 0, "hit", ("ones", "x", "d", "hit")),
            ("span", ("get", "g", 1), ("sub", "k", 1), ("xor", "x", ("get", "g", 0)), "d",
              ("span", ("get", "g", 1), ("sub", "k", 1), "x", "d", "hit"))))),
 "main": (["input"], ("if", ("eq", ("len", "input"), 3), ("start", ("get", "input", 0), ("get", "input", 1), ("get", "input", 2)), NO)),
 "start": (["n", "G", "d"], ("if", ("matrix", "G", ("len", "G"), "n"),
            ("if", ("eq", ("span", ("chain", "G", "n", ("len", "G"), 0), ("len", "G"), 0, "d", 1), 2), YES, NO), NO)),
}
defs = {k: old["program"]["definitions"][k] for k in ("eq", "le", "vecScan", "vec", "matrixScan", "matrix")}
defs = {"main": None, "start": None, **defs}
for name, (ps, body) in new.items(): defs[name] = sites(body, name, ps)
pool = {k: old["pool"][k] for k in ("zero", "one", "two", "three", "empty", "none", "true", "false")}
pool["yes"] = ["case", "code", 4, 0, "empty"]
doc = {"declarations": old["declarations"], "builtin_pool": old["builtin_pool"], "pool": pool, "program": {"entry": "main", "definitions": defs}}
Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("program.json")).write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
