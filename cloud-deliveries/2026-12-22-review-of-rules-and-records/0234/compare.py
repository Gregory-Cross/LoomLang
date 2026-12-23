"""Compare deval.py (from the definition's text) with the reference evaluator on every a3a-pair/a3b-pair start of the repository.
usage: python3 -B compare.py REPO EVALUATOR repo|small|random|host [--fault NAME] [--seed N] [--count N]"""
import collections, copy, hashlib, json, os, pathlib, random, sys, argparse
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "reference-build")]
sys.setrecursionlimit(20000)
import admit, deval, normal
from run_start import run
def collect(repo, profiles=("a3a-pair", "a3b-pair")):
    out = []
    def walk(x, p):
        if isinstance(x, dict):
            c = x.get("context")
            if "program" in x and isinstance(c, dict) and isinstance(c.get("descriptors"), dict):
                if c["descriptors"].get("profile") in profiles: out.append((p, x))
                return
            for v in x.values(): walk(v, p)
        elif isinstance(x, list):
            for v in x: walk(v, p)
    for r, ds, fs in os.walk(repo):
        ds[:] = sorted(d for d in ds if d not in (".git", "cloud-deliveries"))
        for f in sorted(fs):
            if f.endswith(".json"):
                try: walk(json.load(open(os.path.join(r, f), encoding="utf-8")), os.path.relpath(os.path.join(r, f), repo))
                except ValueError: pass
    return out
raw = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
class Tally:
    def __init__(s): s.kinds = collections.Counter(); s.bad = []; s.events = s.rows = 0; s.cov = collections.Counter()
    def check(s, exe, doc, obs, faults=(), name=""):
        b = raw(doc); code, rows, err, _ = run(exe, b, obs); a = admit.admit(b, obs)
        if code == 2: ref = "tool"
        elif code == 0 and rows and rows[0]["kind"] == "pre-entry": ref = "pre-entry"
        elif code == 0: ref = "start"
        else: ref = "exit %d" % code
        if a[0] != ref: s.bad.append((name, obs, "admission mine=%s ref=%s | %s | %s" % (a[0], ref, str(a[1])[:120] if a[0] != "start" else "", err.strip()[:200]))); s.kinds["admission differs"] += 1; return None
        if ref == "tool":
            s.kinds["tool error"] += 1; return None
        if ref == "pre-entry":
            s.kinds["pre-entry " + rows[0]["report"]["cause"]] += 1
            if a[1] != rows[0]["report"]: s.bad.append((name, obs, "report mine=%s ref=%s" % (a[1], rows[0]["report"])))
            return None
        res = deval.run(a[1], faults); m = normal.mine(res, obs); r = normal.reference(rows, obs); e = r[1]
        s.kinds[{"cut": "cut " + str(e.get("axis")), "host": "host stop"}.get(e["end"], e["end"])] += 1; s.rows += len(r[0])
        for x in r[0]:
            if x["kind"] == "event":
                s.events += 1; s.cov["event " + x["op"]] += 1; s.cov["interned " + str(x["interned"])] += x["interned"] is not None
                if x["S"]: s.cov["work-short interval"] += 1
                if x["host"]: s.cov["host " + x["host"][0]] += 1
                if any(o[2] for o in x["operands"]): s.cov["bare none as operand"] += 1
            else: s.cov[x["kind"] + (" " + x["sel"] if x["kind"] == "select" else " none matched" if x["kind"] == "matcher" and not x["selected"] else "")] += 1
            if x["kind"] == "matcher": s.cov["rejected heads"] += len(x["rejected"])
        d = normal.difference(m, r)
        if d: s.bad.append((name, obs, d))
        return r
    def report(s, title):
        print("==", title); print("runs", sum(s.kinds.values()), dict(sorted(s.kinds.items()))); print("priced reaches", s.events, "rows", s.rows); print("coverage", dict(sorted(s.cov.items())))
        print("DIFFERENT", len(s.bad)); [print("  ", *b) for b in s.bad[:12]]
def distinct(starts):
    seen, out = {}, []
    for p, d in starts:
        k = hashlib.sha256(json.dumps(d, sort_keys=False, ensure_ascii=False).encode()).digest()
        if k not in seen: seen[k] = p; out.append((p, d))
    return out
if __name__ == "__main__":
    A = argparse.ArgumentParser(); A.add_argument("repo"); A.add_argument("exe"); A.add_argument("mode"); A.add_argument("--fault", action="append", default=[]); A.add_argument("--seed", type=int, default=1); A.add_argument("--count", type=int, default=400)
    a = A.parse_args(); T = Tally(); S = collect(a.repo); D = distinct(S)
    if a.mode == "repo":
        by = collections.Counter(p if "/E3/" not in p else os.path.dirname(p) for p, _ in S); print("starts found", len(S), "distinct", len(D), dict(by))
        print("distinct after dropping batch, start and context labels:", len({json.dumps([d["pool"], d["admissions"], d["offered"], d["grant"], d["declarations"], d["program"], d["selection"], d["builtin_pool"] if "builtin_pool" in d else None, d["context"]["schedule"], d["context"]["descriptors"]["profile"]], sort_keys=True) for _, d in D}))
        for p, d in D:
            for o in ("ordinary", "linked-exact"): T.check(a.exe, d, o, a.fault, p + ":" + str(d.get("start")))
        T.report("repository starts" + str(a.fault))
    else:
        import extend; extend.go(a, D, T)
    sys.exit(1 if T.bad else 0)
