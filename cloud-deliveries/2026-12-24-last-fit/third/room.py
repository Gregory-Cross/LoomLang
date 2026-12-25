#!/usr/bin/env python3
"""room.py CLONE FOLDER EVALUATOR : the kept text `turns` with other sizes of its driver's array, at both places. FOLDER is new. What the check says and what the real image does."""
import json, os, re, subprocess, sys
from pathlib import Path
sys.argv[4:] = []
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import gen as g
raw = (g.F / "texts/turns.json").read_bytes(); im = g.Images(g.D, raw); J = g.judge()
offer = g.wire(json.loads(raw), "ordinary", re.search(r'program=\{"(\w+)"', im.text)[1]); first = None
(g.D / "none").write_text("\n")
for n in (2, 3, 2**10, 2**17, 2**20, 2**32, 2**38, 2**58, 2**62, 2**63 - 1, 2**64 + 1, 2**64 + 2):
    t = im.text.replace("cell pass[2];\na1_carry(r,call,given,pass,2)", f"cell pass[{n}];\na1_carry(r,call,given,pass,{n})"); (g.D / "t").write_text(t, newline="\n")
    v = g.sh([J, "laid", g.D / "t", g.D / "none"], cap=False).stdout.decode().strip(); x, why = im.build(t)
    if not x: print(n, v, "not built:", why); continue
    p = g.run(x, offer); first = first or p.stdout; said = f"{n} {v} exit {p.returncode}, " + ("same record" if p.stdout == first else f"{len(p.stdout.splitlines())} lines without the last")
    if n == 2**20:
        r, w = os.pipe(); q = subprocess.run(["bash", "-c", f"ulimit -s unlimited; exec {x}"], input=offer, capture_output=True, pass_fds=(w,), env={"LOOM_M1_READY": str(w)}); os.close(r); os.close(w)
        said += f"; with an unlimited stack exit {q.returncode}, " + ("same record" if q.stdout == first else "another")
    print(said)
