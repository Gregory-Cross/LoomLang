#!/usr/bin/env python3
"""shelf_faults.py TREE: plants faults in copies and has Lean read the theorems of Shelf4/FromFile again; each must be refused. TREE is a tree with the patches, in which
reference/lean/E4-shelf is built. Needs `lake` and `lean` in the PATH."""
import os, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
tree = Path(sys.argv[1]).resolve(); shelf = tree / "reference/lean/E4-shelf"
path = subprocess.run(["lake", "env", "printenv", "LEAN_PATH"], cwd=shelf, capture_output=True, text=True, check=True).stdout.strip()
START, P08 = "reference/lean/E4-shelf/starts/", "examples/08-prime-proof-tree/program.json"
TOOL, F = "reference/lean/E4/LoomE4/CodedFile.lean", "reference/lean/E4-shelf/Shelf4/FromFile/"
FAULTS = [      # title, file, text, instead, module to read
 ("control: no fault", None, None, None, "Sum"), ("control: no fault", None, None, None, "Prime"),
 ("the program inside the file of 08 has two operands exchanged", START + "08-prime-proof-tree.json", "PRIM", None, "Prime"),
 ("the shelf's program.json of 08 has two operands exchanged", P08, "PRIM", None, "Prime"),
 ("the file of 08 asks about 11, with the evidence for 7", START + "08-prime-proof-tree.json", ":7,", ":11,", "Prime"),
 ("the theorem says that 11 is prime", F + "Prime.lean", "PrimeNat 7", "PrimeNat 11", "Prime"),
 ("the theorem on 01 says 6", F + "Sum.lean", ".nat 5", ".nat 6", "Sum"), ("the theorem on 01 says 31 work", F + "Sum.lean", "= ⟨32, 3⟩ := by", "= ⟨31, 3⟩ := by", "Sum"),
 ("the tool writes another number for the file", TOOL, "(mkRawNatLit p.value)", "(mkRawNatLit (p.value + 1))", "Sum"),
 ("the tool writes another number for the file", TOOL, "(mkRawNatLit p.value)", "(mkRawNatLit (p.value + 1))", "Prime"),
 ("the tool writes another input", TOOL, "| .nat n => .app (.const ``Value.nat []) (mkRawNatLit n)", "| .nat n => .app (.const ``Value.nat []) (mkRawNatLit (n + 1))", "Prime"),
 ("the tool leaves the last element out of each list", TOOL, "| .arr l => .arr (l.map code)", "| .arr l => .arr (l.dropLast.map code)", "Sum")]
def swap(text):
    """The first operation on two different sites, exchanged."""
    import re
    m = re.search(r'"prim",\s*"\w+",\s*\[\s*("\w+"),\s*("\w+")\s*\]', text); assert m and m[1] != m[2]
    return text[:m.start()] + m[0].replace(m[1], "\0").replace(m[2], m[1]).replace("\0", m[2]) + text[m.end():]
def one(f):
    title, file, old, new, module = f; began = time.time()
    with tempfile.TemporaryDirectory() as t:
        top = Path(t)
        for d in ("reference/lean/E4-shelf/Shelf4/FromFile", "reference/lean/E4-shelf/starts", "examples", "reference/lean/E4/LoomE4"): shutil.copytree(tree / d, top / d)
        if file:
            p = top / file; s = p.read_text(encoding="utf-8")
            assert old == "PRIM" or old in s, title
            p.write_text(swap(s) if old == "PRIM" else s.replace(old, new, 1), encoding="utf-8")
        over = top / "over"; (over / "LoomE4").mkdir(parents=True); (over / "Shelf4/FromFile").mkdir(parents=True)
        env = {**os.environ, "LEAN_PATH": f"{over}:{path}"}
        def lean(cwd, src, out):
            p = subprocess.run(["lean", "-s65536", "-o", str(over / out), src], cwd=cwd, env=env, capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
        if file == TOOL:                     # a folder in the path hides the same name further on, so all of LoomE4 is linked
            built = tree / "reference/lean/E4/.lake/build/lib/lean/LoomE4"
            for q in built.rglob("*.olean"):
                r = over / "LoomE4" / q.relative_to(built); r.parent.mkdir(parents=True, exist_ok=True)
                if q.stem not in ("CodedFile", "CodedRead"): os.symlink(q, r)
            for m in ("CodedFile", "CodedRead"):
                c, o = lean(top / "reference/lean/E4", f"LoomE4/{m}.lean", f"LoomE4/{m}.olean")
                if c: return f"{title} [{module}]: WRONG, the tool doesn't build: {o[:200]}"
        else: shutil.rmtree(over / "LoomE4")
        shutil.rmtree(over / "Shelf4")
        c, o = lean(top / "reference/lean/E4-shelf", f"Shelf4/FromFile/{module}.lean", "x.olean")
    said = next((l for l in o.split("\n") if "error" in l), "passes").split("FromFile/")[-1][:150]
    good = (c == 0) == title.startswith("control")
    return f"{'as it should be' if good else 'WRONG'}: {title} [{module}]: {said} ({time.time() - began:.0f} s)"
with ThreadPoolExecutor(3) as ex:
    rows = list(ex.map(one, FAULTS))
print("\n".join(rows)); bad = sum("WRONG" in r for r in rows); print(f"{len(rows) - bad} of {len(rows)} as they should be"); sys.exit(bool(bad))
