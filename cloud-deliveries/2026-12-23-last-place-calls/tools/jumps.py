"""jumps.py TREE OUT texts|counted|rest : the parts of a1_jumps.py that follow its starts, on Linux. `texts` takes mingw's GCC, whose assembly has the
marks that the check of the image reads; its own answer on a tree without the patch is the same. The other two take the system's gcc."""
import json, runpy, shutil, sys, types
from pathlib import Path
sys.dont_write_bytecode = True
tree, out, part = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3]
sys.argv = ["on_linux.py", str(tree / "compiler/m2/development/a1_jumps.py")]
runpy.run_path(str(Path(__file__).parent / "on_linux.py"), run_name="setup")
import a1_jumps, a1_offer                                                                    # noqa: E402
out.mkdir(parents=True)
build = a1_offer.workshop(out)[0]
if part == "texts":
    a1_offer.TOOLS = ((Path(shutil.which("x86_64-w64-mingw32-gcc")), None),)
    rows = a1_jumps.texts(out)
else:
    rows = list(a1_jumps.counted(build)) if part == "counted" else [*a1_jumps.in_production(build), *a1_jumps.without_jumps(build)]
for r in rows:
    if r["differ"]:
        print("BAD", json.dumps(r)[:400])
print(json.dumps(dict(part=part, rows=len(rows), failed=sum(bool(r["differ"]) for r in rows))))
sys.exit(any(r["differ"] for r in rows))
