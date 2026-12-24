"""Second set: loom-e3's answer against the reference's last line and paid pair, run now. usage: rustlive.py SET REFERENCE LOOM-E3 [SHIFT]"""
import collections, concurrent.futures as cf, json, subprocess, sys
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True
import run
def one(job):
    name, obs, ident, raw = job
    p = subprocess.run([sys.argv[2], ident, obs, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
    q = subprocess.run([sys.argv[3], *(["--linked-exact"] if obs == "linked-exact" else [])], input=raw, capture_output=True, timeout=60)
    if p.returncode or q.returncode: return name, obs, "exit %s and %s" % (p.returncode, q.returncode)
    rows = p.stdout.splitlines(); want = dict(json.loads(rows[-1])["projection"])
    for k in ("later_readable_state", "public_actions"): want.pop(k)
    paid = next(json.loads(r)["committed_pair"] for r in reversed(rows) if b'"committed_pair"' in r)
    want["paid"] = dict(work=paid[0], construction=paid[1]); got = json.loads(q.stdout); end = got.pop("end")
    return name, obs, "same " + end if got == want else "DIFFERENT rust %s reference %s" % (str(got)[:300], str(want)[:300])
jobs = [(n, o, i, raw) for n, (r, i, raw) in run.load().items() for o in r["answers"]]
with cf.ThreadPoolExecutor(3) as ex: rows = list(ex.map(one, jobs))
print(collections.Counter(r[2] if r[2].startswith("same") else r[2][:9] for r in rows), len(rows))
for r in rows:
    if not r[2].startswith("same"): print(*r)
