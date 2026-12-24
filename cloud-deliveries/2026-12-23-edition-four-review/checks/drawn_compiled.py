#!/usr/bin/env python3
"""Drawn starts on compiled programs against the evaluator: every byte and the exit, both observers.
    LOOM_TREE=TREE LOOM_EVALUATOR=EVALUATOR python3 drawn_compiled.py FOLDER STARTS.jsonl MODE PROGRAMS
FOLDER is faults/compiled of the branch claude/cloud-2026-12-23-set-for-seven (common.py, cfaults.py, run.c, shim). gcc in place of the pinned compiler, no
launcher and no gate. STARTS is what drawn.py wrote. At most PROGRAMS different program texts are built; all starts of these are run."""
import collections, json, sys, os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.abspath(sys.argv[1])); import common, cfaults
path, mode, most = sys.argv[2], sys.argv[3], int(sys.argv[4]); bundle, emit = common.compiler(common.TREE); texts, offers, raws, refused = {}, {}, {}, collections.Counter()
seen = {}
for key, raw in common.starts(path):
    p = json.loads(raw)["program"]; shape = json.dumps(p, sort_keys=True)
    if shape not in seen and len(seen) >= most: continue
    seen[shape] = 1
    try: o = {x: common.stored(emit.prepare(raw, x)[1]) for x in common.OBSERVERS}; units = bundle.bundle(raw, mode, None, int(mode == "development"))[0]
    except Exception as e: refused["the compiler: " + str(e)[:60]] += 1; continue
    texts[key] = units.pop("program.c"); base = units; offers[key], raws[key] = o, raw
headers = {n: b for n, b in base.items() if n in cfaults.SHARED}; lib = cfaults.library(base); todo = list(dict.fromkeys(texts.values()))
with ThreadPoolExecutor(common.JOBS) as ex: images = dict(zip(todo, ex.map(lambda t: cfaults.executable(t, headers, lib), todo)))
mine = common.run([(f"{k} {o}", offers[k][o], images[t], "image") for k, t in texts.items() for o in common.OBSERVERS], 20, {"RUN_LIB": str(lib)})
theirs = common.run([(f"{k} {o}", common.stored(raws[k]), common.EVALUATOR, k, o, "program-stdin", str(len(raws[k]))) for k in texts for o in common.OBSERVERS], 20)
count = collections.Counter(); bad = []
for i in mine:
    a, b = mine[i], theirs[i]
    if a.exit == b.exit == "0" and a.out == b.out: count["equal"] += 1
    elif a.exit == b.exit == "2": count["both refuse"] += 1
    elif a.exit not in ("0", "2"): count["the image met a limit: " + a.err[:60]] += 1
    else: count["DIFFERENT"] += 1; bad.append((i, a.exit, a.err, b.exit, b.err))
print(json.dumps(dict(mode=mode, starts=len(texts), programs=len(todo), runs=count, not_compiled=refused), indent=1)); print(*bad[:20], sep="\n"); sys.exit(bool(bad))
