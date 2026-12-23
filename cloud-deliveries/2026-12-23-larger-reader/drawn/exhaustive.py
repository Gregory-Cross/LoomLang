"""All x, y in 0..70 for the seven. paid.jsonl: for each op and x one program, the tuple of the 71 results, paid in full.
refused.jsonl: for each op and pair one start, one work short at the operation, with some construction left (0 to 13).
shl.jsonl: for each pair a left shift at a small W."""
import json, random, sys
import model as M
r = random.Random(7)
base = {"admissions": {"h": "e"}, "batch": "X", "builtin_pool": [], "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0",
        "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "declarations": {}, "offered": ["h"]}
N = range(71)
def doc(name, pool, sites, W, C):
    return json.dumps({**base, "grant": {"C": C, "W": W}, "pool": {"e": ["tuple", []], **pool}, "program": {"definitions": {"d": {"parameters": ["p"], "root": "r", "sites": sites}}, "entry": "d"},
                       "selection": ["d", "r", 1], "start": name}, separators=(",", ":")) + "\n"
paid, ref, shl = open("paid.jsonl", "w"), open("refused.jsonl", "w"), open("shl.jsonl", "w")
for op in M.SEVEN:
    for x in N:
        sites = {"r": ["tuple", [f"o{y}" for y in N]]}
        for y in N: sites.update({f"o{y}": ["prim", op, [f"a{y}", f"b{y}"]], f"a{y}": ["literal", f"v{x}"], f"b{y}": ["literal", f"v{y}"]})
        paid.write(doc(f"{op}-{x}", {f"v{y}": y for y in N}, sites, 10 ** 30, 10 ** 30 ))
        for y in N:
            sites = {"r": ["prim", op, ["a", "b"]], "a": ["literal", f"v{x}"], "b": ["literal", f"v{y}"]}
            pool = {f"v{v}": v for v in {x, y}}
            w = M.price(op, x, y, 10 ** 30)[3]
            ref.write(doc(f"{op}-{x}-{y}", pool, sites, 3 + w - 1, r.randrange(14)))
            if op == "shl": shl.write(doc(f"{op}-{x}-{y}", pool, sites, 3 + r.randrange(w), r.choice([r.randrange(14), r.randrange(150)])))
