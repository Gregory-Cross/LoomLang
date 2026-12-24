"""The shelf's three programs that multiply by hand: as they stand, and with mul and divmod put in for their helper definitions.
usage: shelf.py EVALUATOR FOLDER...   A folder is what `examples/run.py NAME --prepare --records FOLDER` writes."""
import json, sys, pathlib
import programs_core as pc
MUL = lambda f, a, b: {"parameters": [a, b], "root": "m", "sites": {"m": ["prim", "mul", ["x", "y"]], "x": ["local", f"{f}.{a}"], "y": ["local", f"{f}.{b}"]}}
print("| Program and input | work as it stands (edition 3) | with mul and divmod, draft | saved % by 1 | 2 | 1+2 | share of mul, divmod |\n|---|---:|---:|---:|---:|---:|---|")
for folder in sys.argv[2:]:
    for f in sorted(pathlib.Path(folder).rglob("*.json")):
        doc = json.loads(f.read_text())
        if "program" not in doc or "definitions" not in doc["program"]: continue
        doc["grant"] = {"W": 10**15, "C": 10**12}; doc["context"]["descriptors"]["profile"] = "a4-pair"
        try: old = pc.measure(sys.argv[1], doc)
        except SystemExit as e: print(f"| {f.stem} | {e} |"); continue
        d = doc["program"]["definitions"]; name = "nmul" if "nmul" in d else "mul"
        d[name] = MUL(name, *d[name]["parameters"])
        if "mmul" in d:
            zero = next(v[1] for v in d["mmul"]["sites"].values() if v[0] == "literal" and doc["pool"][v[1]] in (1, ["natural", 1, "1"]))
            d["mmul"] = {"parameters": ["a", "b", "n"], "root": "g", "sites": {"g": ["get", "d", "i"], "i": ["literal", zero], "d": ["prim", "divmod", ["m", "o"]], "m": ["prim", "mul", ["x", "y"]], "x": ["local", "mmul.a"], "y": ["local", "mmul.b"], "o": ["local", "mmul.n"]}}
        doc["selection"] = [doc["program"]["entry"], doc["selection"][1], 1]
        new = pc.measure(sys.argv[1], doc)
        assert old[3] == new[3], "another answer"
        t = new[0]; w = t["draft"]
        print(f"| {pathlib.Path(folder).name.replace('shelf-','')} {f.stem} | {old[0]['draft']} | {w} | " + " | ".join(f"{100*(w-t[k])/w:.1f}" for k in ("1", "2", "1+2")) + f" | {100*(new[1]['mul.natural']+new[1]['divmod.funded']+new[1]['divmod.short'])//w}% |", flush=True)
