"""The real evaluator with ever less memory, and with ever less room for its output: does any run get a better word than it deserves? Linux only.
usage: python3 hunger.py FOLDER-WITH-run_sheet.py EVALUATOR START.json"""
import collections, concurrent.futures as cf, os, pathlib, resource, subprocess, sys, tempfile
sys.path.insert(0, sys.argv[1]); import run_sheet as r
P = pathlib.Path; ev, raw = sys.argv[2], P(sys.argv[3]).read_bytes()
good, files = r.ask(raw, "ordinary", ev); assert r.verdict(good, files)[0] == "finished"; whole = files["record"]
real = subprocess.Popen; seen = collections.Counter(); bad = 0
def limited(which, n):   # the limit holds for the evaluator alone
    global bad
    def start(call, **k): return real(call, preexec_fn=lambda: resource.setrlimit(which, (n, resource.getrlimit(which)[1])), **k)
    r.subprocess.Popen = start; s, f = r.ask(raw, "ordinary", ev); v, why = r.verdict(s, f); r.subprocess.Popen = real
    right = v == "unfinished" or v == "finished" and f["record"] == whole
    seen[{resource.RLIMIT_AS: "memory", resource.RLIMIT_FSIZE: "output", resource.RLIMIT_STACK: "stack"}[which], v, s["exit"], "whole start read" if s["taken"] == len(raw) else "not read", f["stderr"][:70], right] += 1; bad += not right
for n in range(3_000, 24_000, 150): limited(resource.RLIMIT_AS, n * 1024)
for n in range(0, len(whole) + 5000, max(1, len(whole) // 100)): limited(resource.RLIMIT_FSIZE, n)
for n in range(130, 500, 10): limited(resource.RLIMIT_STACK, n * 1024)
for k, v in seen.items(): print(v, *k)
print(bad, "runs with a better word than they deserve")
