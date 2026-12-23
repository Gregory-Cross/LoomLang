"""Real resume from a checkpoint: stop the evaluator at an entry of `eval`, save the live state, begin again in
a new process, and compare  bytes before the cut + bytes after the resume  with the whole stream of the
UNCHANGED evaluator. All E3 starts of corpus.pickle that enter, both observers, up to CUTS cut points each.

usage: python3 -B resume_test.py CORPUS.pickle RESUME_EVALUATOR SCRATCH [CUTS=6] [ONLY]"""
import json, os, pathlib, pickle, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
corpus, exe, scratch = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]); cuts = int(sys.argv[4]) if len(sys.argv) > 4 else 6
only = sys.argv[5] if len(sys.argv) > 5 else ""          # a group such as E3-stops, or short: runs of at most 60 lines
runs = [r for r in pickle.load(open(corpus, "rb")) if r[0].startswith("E3-") and r[4] == 0 and b'"pre-entry"' not in r[5] and (only in r[0] or only == "short" and r[5].count(b"\n") <= 60)]
def go(r, f, env, args=None):
    q = subprocess.run([exe, *(args or [])], input=r[3], capture_output=True, env={**os.environ, **env}, timeout=60)
    return q.returncode, q.stdout, q.stderr
def one(item):
    n, r = item; d = json.loads(r[3]); f = str(scratch / f"state{n}")
    a = [d["batch"] + "/" + d["start"], r[2], "program-stdin", str(len(r[3]))]
    code, whole, err = go(r, f, {"COUNT": "1"}, a)
    if code or whole != r[5]: return r[1], r[2], "the changed evaluator differs without a cut", []
    m = int(err.split()[-1]); at = sorted({round(k * (m - 1) / max(1, cuts - 1)) for k in range(cuts)}) if m > cuts else range(m)
    got = []
    for k in at:
        code, head, err = go(r, f, {"SAVE_AT": str(k), "SAVE_TO": f}, a)
        if code != 7: return r[1], r[2], f"no save at {k}: {err[:200]}", got
        size = os.path.getsize(f)
        code, tail, err = go(r, f, {"RESUME": f})
        ok = code == 0 and head + tail == r[5]
        got.append((k, head.count(b"\n"), len(head), size, ok, "" if ok else f"exit {code} {err[-160:]!r} tail {len(tail)} want {len(r[5]) - len(head)}"))
    os.path.exists(f) and os.unlink(f)
    return r[1], r[2], "", got
with ThreadPoolExecutor(2) as pool: res = list(pool.map(one, enumerate(runs)))
bad = [x for x in res if x[2] or any(not g[4] for g in x[3])]
points = [g for x in res for g in x[3]]
print("runs", len(res), "cut points", len(points), "whole stream restored", sum(g[4] for g in points), "runs with a failure", len(bad))
for x in bad[:8]: print("  ", x[0], x[1], x[2], [g[5] for g in x[3] if not g[4]][:2])
if points:
    if cuts >= 999: print("line boundaries inside the runs", sum(r[5].count(b"\n") - 1 for r in runs), "of them reached by a cut point", sum(len({g[1] for g in x[3]} - {0}) for x in res))
    inner = [(sum(g[3] for g in x[3]) / len(x[3]), len(r[5]), r[5].count(b"\n")) for x, r in zip(res, runs) if x[3]]
    for k in (3, 16, 64, 256): print(f"estimate, stride {k}: whole bytes {sum(a[1] for a in inner)}, mode C with this image at each boundary {sum(int(a[0] * (-(-a[2] // k) + 1)) for a in inner)}")
    z = sorted(g[3] for g in points)
    print("state image bytes: least", z[0], "median", z[len(z) // 2], "most", z[-1])
    big = max(res, key=lambda x: len(x[3]) and x[3][-1][1])
    print("longest run", big[0], big[1], "(line, bytes before, state bytes):", [(g[1], g[2], g[3]) for g in big[3]])
sys.exit(bool(bad))
