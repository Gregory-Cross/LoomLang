"""Build only the Lean source closure that the example uses, in .check.
Run in docs/start/prove after the E3-shelf proofs have been installed.
No package installation or network work.
"""
import os, re, subprocess, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=Path(os.environ.get("LOOM_PROOF_ROOT", ROOT/"reference/lean")).resolve()
OUT=HERE/".check"
OUT.mkdir(exist_ok=True)
env={**os.environ,"LEAN_PATH":str(OUT),"LEAN_NUM_THREADS":"1"}
seen=set()
def build(n):
    if n in seen: return
    seen.add(n)
    rel=Path(*n.split(".")).with_suffix(".lean")
    src=next((p/rel for p in (BASE/"E3",BASE/"E3-shelf") if (p/rel).is_file()),None)
    if src is None:
        if n.startswith(("Lean.","Init.","Std.")) or n in ("Lean","Init","Std"): return
        raise SystemExit("Missing proof source: "+n)
    for i in re.findall(r"^import ([\w.]+)",src.read_text(),re.M):build(i)
    dst=OUT/rel.with_suffix(".olean");dst.parent.mkdir(parents=True,exist_ok=True)
    r=subprocess.run(["lean","-j1","-s65536","-o",str(dst),str(src)],cwd=src.parents[len(n.split("."))-1],env=env,check=True,timeout=120)
    print("Built "+n,flush=True)
build("Shelf.Reading")
build("Shelf.Pell.ShelfAudit")
print("Proof tool ready.")
