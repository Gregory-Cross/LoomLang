"""Each mutant against the oracle: the smallest offer that shows it. python3 -B hunt.py RUNTIME_FOLDER FRAGMENT WORK > hunt.out
The order of size: entries, then slots + admissions + literals + reserved labels, then bytes. The offers looked at: pairs of naturals, all offers of 0 to 3
entries (`check enum`), all orders of 1 to 6 labels or values (`check shapes`); only if none shows it, 200,000 random offers of up to 40 entries."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import mutants
here = Path(__file__).resolve().parent
R, X, W = sys.argv[1:4]
def one(name):
    full = ("today:" if name in mutants.TODAY else "") + name
    b = subprocess.run(["bash", str(here/"build.sh"), R, X, W, "m-"+name, full, "-O2"], capture_output=True, text=True)
    if b.returncode: return name, "DID NOT COMPILE " + b.stderr[-600:] + b.stdout[-300:]
    warned = " (compiler warns)" if "warning:" in b.stderr else ""
    p = subprocess.run(["timeout", "300", W+"/m-"+name, "hunt"], capture_output=True, text=True)
    return name, (p.stdout.strip() or "STOPPED with exit %d" % p.returncode) + warned
with ThreadPoolExecutor(2) as pool:
    for name, line in pool.map(one, mutants.EDITS): print(name + "\t" + line, flush=True)
