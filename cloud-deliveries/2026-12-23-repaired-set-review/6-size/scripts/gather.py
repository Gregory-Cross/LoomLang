"""gather.py S OUT : reads every fault list, plants each edit in memory and writes faults.json: one row per different planted source.
Order of attempts: the decided sources as they are; today's sources joined with the decided names by diff3; today's sources alone (names `today`)."""
import hashlib, json, subprocess, sys, tempfile, importlib.util
from pathlib import Path
S, out = Path(sys.argv[1]), Path(sys.argv[2])
A = S/"authors/cloud-deliveries/2026-12-23-one-test-set/work"
R = S/"rev/cloud-deliveries/2026-12-23-review-of-the-test-set"
BASE = {"evaluator": (S/"ref-decided-src", S/"ref-today"), "compiled": (S/"repo-decided/compiler/m2", S/"repo/compiler/m2")}
def rows(p): return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
given = []
def add(lst, i, side, title, edits, **k): given.append(dict(list=lst, id=i, side=side, title=title, edits=[list(e) for e in edits], **k))
for r in rows(A/"faults.jsonl"):
    add("author", r["id"], r["side"], r["title"], r["edits"], sha256=r.get("sha256"), offset=r.get("offset"), source=r["list"])
for r in rows(R/"patch/missed-faults.jsonl"): add("patch", r["id"], r["side"], r["title"], r["edits"])
for f in ("faults", "mirrors"):
    for r in rows(R/("4-faults/%s.jsonl" % f)): add("4-faults", r["id"], r["side"], r.get("sentence", ""), r.get("edits") or [[r["file"], r["old"], r["new"]]])
for f in ("faults-ownership", "faults-rules", "faults-rules-2"):
    for r in rows(R/("5-gaps/%s.jsonl" % f)): add("5-gaps", r["id"], r["side"], r["title"], r["edits"])
for f in ("faults", "more-faults"):
    for r in rows(R/("6-sentences/%s.jsonl" % f)): add("6-sentences", r["id"], "evaluator", r["breaks"], r["edits"])
keep = sys.argv[:]; sys.argv = ["x", str(S/"ref-decided-src")]
spec = importlib.util.spec_from_file_location("f2", R/"2-endings/faults.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
for i, t, e in m.F: add("2-endings", i, "evaluator", t, e)
ns = {}; exec((R/"2-endings/compiled_faults.py").read_text().split("tree,suite")[0], ns)
for i, t, f, a, b in ns["F"]: add("2-endings", "c-"+i, "compiled", t, [[f, a, b]])
sys.argv = keep
class No(Exception): pass
def read(base, f):
    p = base/f
    if not p.exists(): raise No("no file "+f)
    return p.read_bytes().decode()
def direct(base, r):
    t = {}
    for e in r["edits"]:
        f = e[0]; x = t.get(f) if f in t else read(base, f)
        if len(e) == 3:
            if x.count(e[1]) != 1: raise No("old text %d times: %s" % (x.count(e[1]), e[1][:60]))
            t[f] = x.replace(e[1], e[2]); continue
        n, old, new = e[1:]
        if r.get("offset") is not None: at = r["offset"]
        else:
            s = 0
            for _ in range(n-1): s = x.index("\n", s)+1
            at = x.find(old, s); end = x.find("\n", s)
            if at < 0 or at > end: raise No("not in line %d: %s" % (n, old[:60]))
        if x[at:at+len(old)] != old: raise No("not at the offset: "+old[:60])
        t[f] = x[:at]+new+x[at+len(old):]
    if r.get("sha256") and hashlib.sha256(next(iter(t.values())).encode()).hexdigest() != r["sha256"]: raise No("the planted text has another digest than the list says")
    return t
def join(side, t):
    dec, tod = BASE[side]; out = {}
    for f, x in t.items():
        a, b = read(tod, f), read(dec, f)
        if a == b: out[f] = x; continue
        with tempfile.NamedTemporaryFile("w", suffix=".x", newline="") as g:
            g.write(x); g.flush()
            p = subprocess.run(["diff3", "-m", g.name, str(tod/f), str(dec/f)], capture_output=True)
        if p.returncode: raise No("the decided names touch the same lines")
        out[f] = p.stdout.decode()
    return out
seen, planted, stats = {}, [], []
for r in given:
    side = "evaluator" if r["side"] == "decided" else r["side"]; dec, tod = BASE[side]; why = []; t = None
    if r["side"] == "decided":
        t, names, way = direct(tod, r), "decided", "today's sources with the author's own decided edits"
    else:
        for names, way, go in (("decided", "direct", lambda: direct(dec, r) if all(len(e) == 3 for e in r["edits"]) else (_ for _ in ()).throw(No("bound to a line of today's source"))),
                               ("decided", "joined", lambda: join(side, direct(tod, r))), ("today", "today", lambda: direct(tod, r))):
            try: t = go(); break
            except No as e: why.append(str(e))
    row = {k: r[k] for k in ("list", "id", "side", "title")}
    if t is None: stats.append(dict(row, planted=False, why=why)); continue
    base = dec if names == "decided" else tod
    t = {f: x for f, x in t.items() if x != read(base, f)}
    if not t: stats.append(dict(row, planted=False, why=["the edit changes nothing", way])); continue
    h = hashlib.sha256(json.dumps([side, names, sorted(t.items())]).encode()).hexdigest()
    stats.append(dict(row, planted=True, way=way, names=names, key=h[:12], why=why))
    if h not in seen: seen[h] = 1; planted.append(dict(key=h[:12], side=side, names=names, title=r["title"], given=[], texts=t))
    next(p for p in planted if p["key"] == h[:12])["given"].append(r["list"]+"/"+r["id"])
json.dump(planted, open(out/"planted.json", "w")); json.dump(stats, open(out/"given.json", "w"), indent=0, ensure_ascii=False)
import collections
print(len(given), "rows given", collections.Counter((r["list"], r["side"]) for r in given))
print("planted differently:", len(planted), collections.Counter((p["side"], p["names"]) for p in planted))
print(collections.Counter((s["side"], s.get("way", "NOT PLANTED")) for s in stats))
for s in stats:
    if not s["planted"] or s["names"] == "today": print(s["list"], s["id"], s["title"][:80], s["why"])
