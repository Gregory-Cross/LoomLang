"""Carries the faults of the earlier banks whose text patch 9 moved over to the new text, and changes nothing else about them.
python3 port.py TREE BANK_FOLDER OUT_FOLDER"""
import json, sys, os
tree, bank, out = sys.argv[1:4]
ML = [("(n (bitwise_steps ~r ~widest))", "(n (r + 1))"), ("(bitwise_steps ~r ~widest)", "(r + 1)"),
  ("then make Short (Some (a+4)) bound (scale 8 p) twice common", "then make Short (Some (a+4)) bound (scale 8 p)\n            (if Option.is_none zero_mark then twice else Nat.of_int bound (* E4: a digits of the remainder, one 0 and three cells *)) common"),
  ("let width = match row with `Mul | `Bits Shl -> Bits.grown ~site ~visit construction | _ -> Bits.small construction in", "let width = if e4 s.profile then Bits.grown ~site ~visit construction else Bits.small construction in"),
  ("Widths.Interval (bound 5, bound plan.bound)", "Widths.Interval (bound (max 5 (x-y+4)), bound plan.bound)")]
C = [("A4_BIT_STEPS(m,R)", "A4_BIT_STEPS(R)"), ("T=8*p; gamma=2*R;", "T=8*p; gamma=R;"), ("lo=b==1 ? a+4 : 5; hi=b==1 ? a+4 : R;", "lo=b==1 ? a+4 : a-b>1 ? a-b+4 : 5; hi=R;"), ("lo=b==1 ? a+4 : 5;", "lo=b==1 ? a+4 : a-b>1 ? a-b+4 : 5;"), ("hi=b==1 ? a+4 : R;", "hi=R;")]
os.makedirs(out, exist_ok=True); src = open(tree + "/reference/ocaml/src/program.ml").read()
def ok(m, text): return all(text(m).count(e["old"]) == 1 for e in m["edits"])
for name, text, maps in (("evaluator", lambda m: src, ML), ("holdout", lambda m: src, ML), ("compiled", lambda m: open(tree + "/compiler/m2/" + m["file"]).read(), C)):
    rest, moved = [], []
    for m in json.load(open(f"{bank}/{name}/mutants.json")):
        if ok(m, text): continue
        n = json.loads(json.dumps(m))
        for e in n["edits"]:
            for a, b in maps:
                if text(n).count(e["old"]) == 1: break
                if a in e["old"]: e["old"] = e["old"].replace(a, b); e["new"] = e["new"].replace(a, b)
        (moved if ok(n, text) and all(e["old"] != e["new"] for e in n["edits"]) else rest).append(n)
    json.dump(moved, open(f"{out}/{name}-moved.json", "w"), indent=1); print(name, "moved", len(moved), "by hand", [(m["id"], [(e["old"][:200], e["new"][:260]) for e in m["edits"]]) for m in rest])
# By hand. A fault that still speaks of the old count would be another, coarser fault: it gets the new count.
ev, ho, cc = (json.load(open(f"{out}/{n}-moved.json")) for n in ("evaluator", "holdout", "compiled"))
for m in ev:
    for e in m["edits"]:
        if "divmod.short" in m["id"] or m["id"] == "price-divmod-KL-funded-only": e["new"] = e["new"].replace("(scale 2 (Nat.of_int (bound-1)))", "(Nat.of_int (bound-1))").replace(" twice", " (Nat.of_int bound)").replace("Nat.add (Nat.of_int bound) Nat.one", "Nat.of_int (bound+1)")
        if m["id"] == "S-divmod-high": e["new"] = e["new"].replace("(bound 5,", "(bound (max 5 (x-y+4)),")
ev = [m for m in ev if m["id"] != "S-divmod-tight"]      # patch 9 made it the rule
ho = [m for m in ho if m["id"] != "H-div-S-tight"]        # the same
one = "{ price = price (n r) (n (a + b)) (n (r + 1)); from_headers = false; widths }"
ev.append(dict(id="price-bitwise-gamma-old", what="and, or, xor: gamma is 2(m+1)", edits=[dict(old=one, new=one.replace("(n (r + 1))", "(n (2 * (widest + 1)))"))]))
ho.append(dict(id="H-and-p", what="p of and is taken from twice the smaller width", edits=[dict(old=one, new=one.replace("(n (a + b))", "(n (match op with And -> 2 * r | _ -> a + b))"))]))
for m in ho:
    if m["id"] == "H-and-gamma": m["edits"][0]["old"], m["edits"][0]["new"] = one, one.replace("(n (r + 1))", "(n (match op with And -> widest + 1 | _ -> r + 1))")
for m in cc:
    for e in m["edits"]: e["new"] = e["new"].replace("gamma=2*R+1;", "gamma=R+1;").replace("A4_BIT_STEPS(m,m)", "A4_BIT_STEPS(m)")
cc.append(dict(id="widths-funded-greatest", what="the greatest construction of a funded division is R-1", file="runtime/a4_nat.c", edits=[dict(old="a-b>1 ? a-b+4 : 5; hi=R;", new="a-b>1 ? a-b+4 : 5; hi=b==1 ? a+4 : R-1;")]))
for m in ev + ho: assert ok(m, lambda m: src), m["id"]
for m in cc: assert ok(m, lambda m: open(tree + "/compiler/m2/" + m["file"]).read()), m["id"]
json.dump(ev + ho, open(out + "/ml.json", "w"), indent=1)
new = {m["id"]: m for m in cc}; json.dump([new.get(m["id"], m) for m in json.load(open(bank + "/compiled/mutants.json"))], open(out + "/c.json", "w"), indent=1)
print(len(ev), len(ho), len(cc))
