#!/usr/bin/env python3
"""faults.py TREE NEW_FOLDER EVALUATOR    sixteen faults in the note and its command. Each goes into a copy of its own, and the kept test must complain. First the clean tree."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R, C, N, L = "compiler/m2/runtime/", "compiler/m2/integration/child.c", "compiler/run-note.py", "compiler/linux-compile.py"
FAULTS = [
    ("1 the program ends with 0 for a whole note", C, "return 5;", "return 0;"),
    ("2 the missing amount is that of the other allowance", R+"a1_note.h", "e->state==WORK?e->deficit.w:e->deficit.c", "e->state==WORK?e->deficit.c:e->deficit.w"),
    ("3 the price is right, the count of steps lacks one", R+"a1_note.h", "(unsigned long long)r->prefix", "(unsigned long long)r->prefix-1"),
    ("4 every place is told as visit 1", R+"a1_note.h", "r->end.visit=r->im->visits[e->i]", "r->end.visit=1"),
    ("5 the line of a let still goes out", R+"a1_case.h", "    A1_NO_LINE(true);\n", ""),
    ("6 the line of a search among rules still goes out", R+"a1_rules.h", "    A1_NO_LINE(true);\n", ""),
    ("7 a program is made without its list though nobody asked", L, 'compiler="gcc", note=False', 'compiler="gcc", note=True'),
    ("8 the note names a limit one too high", N, '"%d\\n" % room', '"%d\\n" % (room + 1)'),
    ("9 only the first 4,000 bytes of the program's words are read, as linux-compile.py does", N, "ending(said, p.returncode)", "ending(said[:4000], p.returncode)"),
    ("10 a line of the record that comes in two parts loses the first", N, "left += new\n", "left = new\n"),
    ("11 the rest of construction is counted from the work; run and check share the mistake", N, 'grant["C"] - c, grant["W"]', 'grant["W"] - c, grant["W"]'),
    ("12 an unknown amount is told as 0", R+"a1_note.h", "r->end.certified=e->certified;", ""),
    ("13 the started program has no bound on storage", N, ", preexec_fn=lc.storage)", ")"),
    ("14 when the command is ended, its program goes on alone", N, "    except BaseException: p.kill(); p.wait(); raise                       # the command", "    except ZeroDivisionError: raise # the command"),
    ("15 a limit of the program is told as a stop that the start orders", R+"a1_note.h", "e->cause==r->o->stop_cause", "e->cause!=0"),
    ("16 a pair is answered without its quotes", R+"a1_records.c", "    if (b && b->kind!=A1_NATURAL) { P(\"\\\"\"); append(&r->answer,\"\\\"\",1); }\n", ""),
]
tree, out, evaluator = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]; out.mkdir()
def one(k):
    name, file, a, b = FAULTS[k] if k is not None else ("0 the clean tree", None, "", ""); t = out / str(0 if k is None else k + 1)
    for part in ("compiler", "docs/start"): shutil.copytree(tree / part, t / part, copy_function=os.link)      # hard links: the changed file is made anew
    if file:
        f = t / file; text = f.read_text(); assert text.count(a) == 1, (name, text.count(a)); f.unlink(); f.write_text(text.replace(a, b))
    p = subprocess.run([sys.executable, "compiler/run_note_test.py", str(t) + "-out", "--evaluator", evaluator], cwd=t, capture_output=True, text=True, timeout=300)
    return name, p.returncode, [l[5:].split(" | ")[0] for l in p.stdout.split("\n") if l.startswith("FAIL")] or p.stderr.strip().split("\n")[-1:]
with ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, [None, *range(len(FAULTS))]))
for name, x, why in rows: print(name, "|", "passes" if not x else "SEEN by %d: %s" % (len(why), "; ".join(why[:3])))
bad = [r[0] for r in rows[1:] if not r[1]] + [r[0] for r in rows[:1] if r[1]]; print("NOT AS DUE: " + "; ".join(bad) if bad else "all seen, the clean tree passes"); sys.exit(bool(bad))
