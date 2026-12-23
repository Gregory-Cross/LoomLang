#!/usr/bin/env python3
"""All 13 suites (904 runs) on one evaluator, against the record digests bound in run.py.
Also counts how the starts end, to see which frozen records show a refusal at all.
usage: python3 replay_suites.py REPOSITORY EVALUATOR"""
import collections, hashlib, json, pathlib, runpy, subprocess, sys
sys.dont_write_bytecode = True
r = runpy.run_path(str(pathlib.Path(sys.argv[1]) / "reference/ocaml/run.py"))
total, bad, codes, causes = 0, 0, collections.Counter(), collections.Counter()
for suite, (gen, count) in r["SUITES"].items():
    h, size, n = hashlib.sha256(), 0, 0
    for name, observers, *args in gen({}):
        for obs in observers:
            a, data = list(args), None
            if a[0] == "program" and len(a[1]) > 100000: data = bytes.fromhex(a[1]); a = ["program-stdin", str(len(data))]
            p = subprocess.run([sys.argv[2], name, obs, *a], input=data, capture_output=True, timeout=30)
            h.update(p.stdout); size += len(p.stdout); n += 1; codes[p.returncode, bool(p.stderr)] += 1
            for l in p.stdout.splitlines():
                if b'"kind":"pre-entry"' in l:
                    rep = json.loads(l).get("report"); causes[rep.get("cause", rep.get("detail")) if isinstance(rep, dict) else "?"] += 1
    ok = (size, h.hexdigest()) == r["REFERENCE_RECORDS"][suite][None] and n == count
    bad += not ok; total += n; print(suite, n, "same" if ok else "DIFFERENT", flush=True)
print(total, "runs,", bad, "suites different; (exit, stderr):", dict(codes)); print("pre-entry reports:", dict(causes))
