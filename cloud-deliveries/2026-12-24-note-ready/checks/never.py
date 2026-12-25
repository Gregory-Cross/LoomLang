#!/usr/bin/env python3
"""never.py TREE NEW_FOLDER EVALUATOR    two faults that no note can show: the kept test of the note must PASS with them. The first is one of the runtime, and the list shows it."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
FAULTS = [("a: each value formed gets a number too many, so the names in the list are wrong", "compiler/m2/runtime/a1_runtime.c", "if (e->box->state==PRIVATE) ++r->formed;", "if (e->box->state==PRIVATE) r->formed+=2;"),
          ("b: the note says linked-exact, but the program was asked for ordinary", "compiler/run-note.py", "offer = a1_emit.prepare(raw, observer)[1]", 'offer = a1_emit.prepare(raw, "ordinary")[1]')]
tree, out, evaluator = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; out.mkdir()
def one(k):
    name, file, a, b = FAULTS[k]; t = out / str(k)
    for part in ("compiler", "docs/start"): shutil.copytree(tree / part, t / part, copy_function=os.link)
    f = t / file; text = f.read_text(); assert text.count(a) == 1, name; f.unlink(); f.write_text(text.replace(a, b)); ask = lambda *x: subprocess.run([sys.executable, *map(str, x)], cwd=t, capture_output=True, text=True)
    p = ask("compiler/run_note_test.py", str(t) + "-out", "--evaluator", evaluator); q = ask("compiler/linux-compile.py", "docs/start/sum-4.json", str(t) + "-list", "--evaluator", evaluator)
    return name, "the note's test " + ("passes" if not p.returncode else "SEES IT"), "with the list: " + next(l for l in q.stdout.split("\n") if "bytes agree" in l)
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(one, range(2)): print(" | ".join(r))
