"""cpu.py OLD HIS NEW: seconds of processor time of each reader on one large document, the least of 5 turns. Other work on the machine counts less than with a clock."""
import os, resource, subprocess, sys, tempfile
from pathlib import Path
src = (Path(__file__).parent / "size.py").read_text().split("def run(b, n):")[0]
for kind, n in (("lengths", 5000), ("lets", 2500), ("chain", 5000), ("chainback", 5000), ("wide", 5000), ("pool", 5000), ("array", 1000000), ("string", 5000000)):
    g = {}; exec(src.replace("old, new, kind = sys.argv[1:4]", f"kind = {kind!r}"), g)
    x = g["doc"](n); best = {}
    with tempfile.NamedTemporaryFile() as f:
        f.write(b"%d\n" % len(x) + x + b"\n"); f.flush()
        for turn in range(5):
            for who, b in list(zip(("old", "his", "new"), sys.argv[1:4]))[::(-1) ** turn]:
                a = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime
                subprocess.run([b, f.name, "short"], check=True, capture_output=True)
                t = resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime - a; best[who] = min(t, best.get(who, 9e9))
    print(kind, n, *(f"{w} {t:.2f}" for w, t in best.items()), flush=True)
