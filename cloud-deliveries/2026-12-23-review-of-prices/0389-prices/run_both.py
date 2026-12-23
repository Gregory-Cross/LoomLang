"""Runs starts of the draft with and, or, xor in two builds: the draft's evaluator and the one with the one-line change (gamma = R+1).
Usage: run_both.py DRAFT_REF ONE_REF STARTS_FOLDER. Grants are raised so that every run completes."""
import json, subprocess, sys, glob
def run(ref, d):
    h = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode().hex()
    out = subprocess.run([ref, d["batch"] + "/" + d["start"], "ordinary", "program", h], capture_output=True, timeout=20).stdout
    return [json.loads(l) for l in out.splitlines()]
def prices(x):
    if isinstance(x, dict):
        if "e4_price" in x: yield x["e4_price"]
        for v in x.values(): yield from prices(v)
    elif isinstance(x, list):
        for v in x: yield from prices(v)
n = differ = 0
for f in sorted(glob.glob(sys.argv[3] + "/**/*.json", recursive=True)):
    d = json.load(open(f)); t = json.dumps(d)
    if not any('"prim","%s"' % o in t.replace(" ", "") for o in ("and", "or", "xor")): continue
    g = d.get("context", d).get("grant") or d.get("grant")
    if not g: continue
    for k in g: g[k] = 10 ** 6
    a, b = run(sys.argv[1], d), run(sys.argv[2], d)
    pa, pb = ([p for r in v for p in prices(r) if p.get("route", "").split(".")[0] in ("and", "or", "xor") and "gamma" in p] for v in (a, b)); assert len(pa) == len(pb)
    for p, q in zip(pa, pb):
        if p["route"].endswith("wrong-kind"): assert p == q; continue
        m, t_ = max(p["a"], p["b"]), min(p["a"], p["b"]) if p["route"] == "and.natural" else max(p["a"], p["b"])
        assert p["gamma"] == 2 * (m + 1) and q["gamma"] == t_ + 1 and {k: v for k, v in p.items() if k != "gamma"} == {k: v for k, v in q.items() if k != "gamma"}, (f, p, q); n += 1
    differ += a != b
print(n, "quotes of and, or, xor compared; only gamma differs and it is 2(m+1) against R+1;", differ, "records differ")
