"""sets.py EVALUATOR STARTS... : the page-only deriver on larger sets of starts, whole records.
Written after the comparison of the twelve. One reading of the frozen deriver is put right here: the digits s of ["natural",w,s] are a JSON text."""
import collections, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import derive
load = derive.Run.load
def load2(r, k):
    e = r.d["pool"][k]
    if isinstance(e, list) and e[0] == "natural": r.d["pool"][k] = int(e[2][::-1], 2)
    return load(r, k)
derive.Run.load = load2
def go(j):
    l, ob = j; d = json.loads(l); b = l.encode()
    try: return j, subprocess.run([sys.argv[1], d["batch"] + "/" + d["start"], ob, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=20)
    except subprocess.TimeoutExpired: return j, None
for path in sys.argv[2:]:
    t = collections.Counter(); ex = []
    jobs = [(l.strip(), ob) for l in open(path, encoding="utf-8") for ob in ("ordinary", "linked-exact")]
    with ThreadPoolExecutor(4) as T:
        for (l, ob), p in T.map(go, jobs):
            if p is None: t["no answer in 20 s"] += 1; continue
            if p.returncode: t["exit %d" % p.returncode] += 1; continue
            if b'"pre-entry"' in p.stdout: t["pre-entry"] += 1; continue
            d = json.loads(l)
            if any(s[0] in ("length", "get") for q in d["program"]["definitions"].values() for s in q["sites"].values()): t["with length or get, not modelled"] += 1; continue
            try: k = "equal" if derive.Run(d, ob).run().encode() == p.stdout else "DIFFERENT"
            except Exception as e: k = "model error " + repr(e)[:80]
            t[k] += 1
            if k not in ("equal",) and len(ex) < 4: ex.append((d["start"], ob))
    print("/".join(path.split("/")[-3:]), dict(t), ex)
