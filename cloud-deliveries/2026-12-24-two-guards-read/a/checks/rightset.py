"""rightset.py TREE EDITION SHARD OF: every start of an edition's set: digest of its printed text in both modes, or its refusal. Same output before and after = no right image refused, no byte moved."""
import sys, json, hashlib, os, time
from pathlib import Path
T = Path(sys.argv[1]); sys.path.insert(0, str(T / "compiler/m2/machine")); sys.dont_write_bytecode = True
import a1_emit
ed, k, m = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); sys.setrecursionlimit(20000)
if ed == "E4": docs = [l for l in (T / "compiler/m2/editions/E4/tests/starts.jsonl").read_bytes().split(b"\n") if l]
elif ed == "E3": docs = [p.read_bytes() for p in sorted((T / "compiler/m2/editions/E3/tests/documents").glob("*.json"))]
else: docs = [p.read_bytes() for e in ("E1", "E2", "E3") for p in sorted((T / f"compiler/m2/editions/{e}").rglob("*.json")) if "tests" not in p.parts]
n = 0
for i, raw in enumerate(docs):
    if i % m != k: continue
    for mode in ("production", "development"):
        try: r = hashlib.sha256(a1_emit.emit(raw, mode)[0]).hexdigest()
        except Exception as e: r = f"{type(e).__name__} {e}"[:160]
        print(ed, i, mode, r)
