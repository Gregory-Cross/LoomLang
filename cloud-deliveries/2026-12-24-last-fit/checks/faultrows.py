"""faultrows.py FOLDER K N [last|build|heavy]    every N-th row from K of E4-text's own table of planted faults, those that the last step must notice, those that stop a light build, or the heavy ones.
So parts can run beside each other: `taskset -c K` first, since the folder's own run binds to the lowest processor it may use."""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True; F = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(F / "checks")); import faults
kind = sys.argv[4]; rows = [r for r in faults.FAULTS if kind == ("last" if r[1] == "last" else "heavy" if faults.heavy(r[1]) else "build")][int(sys.argv[2])::int(sys.argv[3])]; good = 0
for r in rows:
    t = time.time(); ok, said = faults.fault(r); good += ok; print(f"{'noticed' if ok else 'NOT AS DUE'}: {r[0]} | {r[1]} | {time.time() - t:.0f} s\n    {' '.join(said.split())[:170 if ok else 700]}", flush=True)
print(f"{good} of {len(rows)} noticed where they are due"); sys.exit(good != len(rows))
