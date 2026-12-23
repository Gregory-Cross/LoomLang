"""python3 -B matrix.py S REF K : which document of T1, T3a (52), T3b (132), T3c (193 more), A17 notices which fault. Every planted fault is one writer of its own; every document that a healthy
image takes and that agrees with the evaluator is linked with it and run. Part K of 2 (faults by turn). A fault notices if exit, records or stderr differ from the healthy, agreeing run.
To save runs of the author's keys: a document is run for a key fault only if the writer with ALL 150 keys marked shows that key's mark there (marks.json, made first); a key that shows
nowhere in a bank is run over the whole bank."""
from banks import *
import fcntl
part = sys.argv[3]; b = banks(); d, F, chosen = author(); H = json.loads((S / "healthy.json").read_text())
docs = {h: t for k in b for h, (n, t) in unique(b[k]).items()}; cells = [(h, o) for h in docs for o in OBS if H[h][o][0].startswith("same")]
def edit(i):
    if i in OWN: u, old, new, _ = OWN[i]; return planted(u, None, old, new)
    f = F[i]; u = f["file"].split("/")[-1]; t = (REPO / "compiler/m2/runtime" / u).read_text(encoding="utf-8")
    return (u, t, changed(u, t, f))
def changed(u, t, f):
    """At the author's line, moved only as far as the header has grown above it; the offset is the author's own."""
    if f["kind"] == "pure-record-key":
        line = next(n for n, l in enumerate(t.split("\n"), 1) if n >= f["line"] and l.strip() == f["source"].strip()); l = t.split("\n"); s = l[line - 1]
        at = f["_at"]; assert s[at:at + len(f["old"])] == f["old"], f["id"]
        l[line - 1] = s[:at] + f["new"] + s[at + len(f["old"]):]; return "\n".join(l)
    assert t.count(f["old"]) == 1, f["id"]; return t.replace(f["old"], f["new"])
import subprocess
base = {}
for f in F.values():  # the author's byte offset, in the base's own text, gives the column
    if f["file"] not in base: base[f["file"]] = subprocess.run(["git", "-C", str(REPO), "show", "e674e45:" + f["file"]], capture_output=True, check=True).stdout
    if f["kind"] == "pure-record-key":
        t = base[f["file"]]; o = f["offset"]; assert t[o:o + len(f["old"])] == f["old"].encode(), f["id"]; f["_at"] = len(t[t.rfind(b"\n", 0, o) + 1:o].decode())
if part == "marks":
    keys = [f for f in F.values() if f["kind"] == "pure-record-key"]; bench = Bench("marks"); got = {}
    rt = {u: (REPO / "compiler/m2/runtime" / u).read_text(encoding="utf-8") for u in {f["file"].split("/")[-1] for f in keys}}
    # all marks at once: put them in from the right, so that columns stay (old and new have equal lengths anyway)
    for u in list(rt):
        l = rt[u].split("\n"); clean = list(l)
        for f in [f for f in keys if f["file"].endswith("/" + u)]:
            n = next(i for i, x in enumerate(clean, 1) if i >= f["line"] and x.strip() == f["source"].strip()); a = f["_at"]; assert clean[n - 1][a:a + len(f["old"])] == f["old"] and len(f["old"]) == len(f["new"])
            l[n - 1] = l[n - 1][:a] + f["new"] + l[n - 1][a + len(f["old"]):]
        rt[u] = "\n".join(l)
    def one(h):
        try: u = bench.shop.units(docs[h], writer=rt["a1_records.c"])
        except (ValueError, KeyError, TypeError): return
        for n in rt:
            if n in u and n != "a1_records.c": u[n] = rt[n].encode()
        p = bench.shop.link(u, h[:16]); out = {}
        for o in OBS:
            if (h, o) in cellset:
                a = run(p, docs[h], o); x = a[1]
                out[o] = [f["id"] for f in keys if ('"%s"' % f["new"]).encode() in x or f["new"].encode() + b'"' in x]
                for f in keys: x = x.replace(b'"' + f["new"].encode() + b'"', b'"' + f["old"].encode() + b'"')
                assert hashlib.sha256(x).hexdigest() == H[h][o][1], (h, o)
        p.unlink(); got[h] = out
    cellset = set(cells)
    with ThreadPoolExecutor(2) as pool: list(pool.map(one, docs))
    (S / "marks.json").write_text(json.dumps(got)); print(len(got), "documents,", sum(map(len, got.values())), "runs: every one is the healthy text after the marks are taken back"); sys.exit()
marks = json.loads((S / "marks.json").read_text()); w, n = map(int, part.split("/")); out = open(S / ("matrix-%d.jsonl" % w), "a"); have = {json.loads(l)["id"] for f in S.glob("matrix-*.jsonl") for l in open(f)}
bench = Bench("m%d" % w); import time; began = time.time()
def look(bench, i, e, h):
    p = bench.program(docs[h], e, tag=i)
    if not p: return None
    r = {}
    for o in OBS:
        if H[h][o][0].startswith("same"):
            a = run(p, docs[h], o); healthy = H[h][o]
            if hashlib.sha256(a[1]).hexdigest() != healthy[1] or a[2][-120:] != healthy[2]: r[o] = True
    return r
for i in (list(OWN) + list(F))[w - 1::n]:
    if i in have: continue
    if time.time() - began > float(sys.argv[4]): print("more"); break
    try: e = edit(i)
    except AssertionError as x: out.write(json.dumps(dict(id=i, error=repr(x))) + "\n"); continue
    row = dict(id=i, bank={}, direct={}, whole={}); seen = {}
    key = i[0] == "K"
    for k in b:
        u = unique(b[k]); hs = [h for h in u if h in marks]
        if key: want = [h for h in hs if any(i in v for v in marks[h].values())]
        else: want = hs
        if key and want: direct = want[:1]; row["whole"][k] = False
        else: direct = hs; row["whole"][k] = True
        for h in direct:
            if h not in seen: seen[h] = look(bench, i, e, h)
        yes = [u[h][0] for h in direct if seen[h]]; row["direct"][k] = yes
        row["bank"][k] = [u[h][0] for h in want] if key else yes
        if key and want: assert yes, (i, k)
    bench.clear(); out.write(json.dumps(row) + "\n"); out.flush()
print("end of part", part, round(time.time() - began), "s")
