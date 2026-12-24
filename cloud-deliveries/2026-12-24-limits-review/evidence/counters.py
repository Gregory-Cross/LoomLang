"""The four counters that end at 2^62 - 1, made to end at 3: what does the run say? python3 -B counters.py LIMITS.py BUILD NEW_FOLDER"""
import runpy, shutil, subprocess, sys
from pathlib import Path
L = runpy.run_path(sys.argv[1]); build, work = Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(); work.mkdir()
CUT = {"payments": ("old.count=max_int", "old.count=3"), "values formed": ("w.number=max_int", "w.number=3"), "calls": ("w.activation_id=max_int", "w.activation_id=3"),
       "visits of an analysis": ("0x3fff_ffff_ffff_ffffL", "3L")}
# main calls down with 9; down compares, subtracts 1 and calls itself: every counter passes 3
down = {"r": ["case_of", "t", "order", [[1, "e"]], "m"], "t": ["prim", "compare", ["i", "z"]], "i": ["local", "down.p"], "z": ["literal", "k"], "e": ["literal", "k"],
        "m": ["call", "down", ["s"]], "s": ["prim", "sub", ["i2", "o"]], "i2": ["local", "down.p"], "o": ["literal", "x"]}
d = L["E3"](dict(r=["call", "down", ["a"]], a=["local", "main.p"]), dict(x=1, k=0, n=9), definitions=dict(down=dict(parameters=["p"], root="r", sites=down)))
d["admissions"]["h"] = "n"
if len(sys.argv) > 4: d["context"]["descriptors"]["profile"] = sys.argv[4]
real = L["ask"](build / "evaluator", d, "ordinary"); print("real: exit", real[0], len(real[1].splitlines()), "lines", real[2])
for k, (name, (old, new)) in enumerate(CUT.items()):
    f = work / str(k); f.mkdir()
    for x in build.iterdir():
        if x.suffix in (".ml", ".mli", ".cmi", ".cmx", ".o"): shutil.copy2(x, f)
    p = f / "program.ml"; t = p.read_text(encoding="utf-8"); assert t.count(old) == 1, old; p.write_text(t.replace(old, new), encoding="utf-8")
    for m in ("program", "admission", "driver"): subprocess.run(["ocamlopt", "-w", "-a", "-open", "Compat", "-c", m + ".ml"], cwd=f, check=True)
    subprocess.run(["ocamlopt", "-w", "-a", "-o", "small", "compat.cmx", *(m + ".cmx" for m in L["MODULES"])], cwd=f, check=True)
    code, out, err = L["ask"](f / "small", d, "ordinary")
    print("%s: exit %d, %d whole lines, the beginning of the real record: %s, says %r" % (name, code, len(out.splitlines()), real[1].startswith(out), err))
