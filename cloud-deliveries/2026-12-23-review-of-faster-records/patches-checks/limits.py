"""Small limits of a record, and names that need escapes. python3 -B limits.py NEW_FOLDER limits|escapes [CASE]   CASE 0 to 3 is one program of `limits`, 4 the planted fault
limits: the 4,000,000 bytes become a number from the environment; every limit from 1 to past the longest line, all writers: same exit, stdout, stderr, live record?
escapes: only edition 1 takes them. Expected is the frozen stream of AW02c with Python's JSON spelling of the name put in."""
import collections, concurrent.futures as cf, json, os, sys, time
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "shared")]; import build as B
OUT, WHAT = Path(sys.argv[1]), sys.argv[2]; shop = B.Shop(OUT); began = time.time(); ARMS = B.arms(); pool = cf.ThreadPoolExecutor(3)
def rename(d, f):
    """Longer names for the pool, the sites, and the definitions, everywhere the same."""
    if isinstance(d, dict): return {f(k): rename(v, f) for k, v in d.items()}
    if isinstance(d, list): return [rename(v, f) for v in d]
    return f(d) if isinstance(d, str) else d
if WHAT == "limits":
    K = [("m1_records.c", "#define A1_RECORD_BYTES 4000000", "static size_t limit_now(void) { const char *s=getenv(\"LIMIT\"); return s?(size_t)strtoull(s,NULL,10):4000000; }\n#define A1_RECORD_BYTES limit_now()")]
    base = json.loads((B.M2 / "editions/E3/mixed/G28.json").read_bytes()); w = "w" * 300
    def doc(op, long):
        n = lambda s: s + (w if long else "")
        return dict(base, start="L", pool={n("e"): ["tuple", []], n("none"): ["case", "option", 2, 0, n("e")], n("x"): 2**24 + 5, n("y"): 2**24 + 3}, admissions=dict(h0=n("x")), builtin_pool=[n("e"), n("none")], declarations=[], selection=["d", "n0", 1], grant=dict(W=1000, C=1000),
            program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="n0", sites=dict(n0=["prim", op, ["n1", "n2"]], n1=["local", "d.p"], n2=["literal", n("y")])))))
    def child(p, wire, limit):
        import secrets, subprocess
        r1, w1 = os.pipe(); r2, w2 = os.pipe()
        with subprocess.Popen([str(p)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=(w1, w2), env=dict(LOOM_M1_READY=str(w1), LOOM_M2_LIVE=str(w2), LOOM_M2_CHALLENGE="0" * 32, LIMIT=str(limit))) as q:
            os.close(w1); os.close(w2); out, err = q.communicate(wire)
            for r in (r1, r2):
                with os.fdopen(r, "rb") as f: live = f.read()
        return q.returncode, out, err, live
    bad = 0
    CASE = int(sys.argv[3]); cases = (("add", False), ("compare", False), ("add", True), ("compare", True))
    for op, long in cases[CASE:CASE + 1]:
        d = doc(op, long); images = {a: shop.link(shop.units(d, t, edits=K), "%s%d%s" % (op, long, a)) for a, t in ARMS.items()}; wire = B.wire(d, "ordinary")
        full = child(images["base"], wire, 4000000); longest = max(map(len, full[1].splitlines(True))); ends = [len(l) for l in full[1].splitlines(True)]
        limits = range(1, longest + 3) if not long else sorted({*range(1, longest + 3, 61), *(n + k for n in ends for k in (-2, -1, 0, 1))})
        kinds = collections.Counter(); differ = collections.Counter()
        def at(n): return n, {a: child(p, wire, n) for a, p in images.items()}
        for n, got in pool.map(at, limits):
            b = got["base"]; kinds["exit %d, %d records%s" % (b[0], b[1].count(b"\n"), ", " + b[2].decode().strip() if b[2] else "")] += 1
            for a in got: differ[a] += got[a] != b
        bad += sum(differ.values()); print(op, "names of 300 bytes" if long else "short names", "longest line", longest, "limits tried", sum(kinds.values()), dict(kinds), "| differ from base:", dict(differ), flush=True)
    if CASE < 4: sys.exit(bool(bad))
    t = ARMS["runs-macro"]; x = "n > l->limit - l->length"; assert t.count(x) == 1; d = doc("add", False)
    p, q = (shop.link(shop.units(d, u, edits=K), n) for u, n in ((t.replace(x, "n >= l->limit - l->length"), "early"), (t, "right"))); wire = B.wire(d, "ordinary")
    print("planted: a line that just fits is refused:", sum(child(p, wire, n) != child(q, wire, n) for n in range(1, 6000)), "of 5999 limits differ")
else:
    Z = B.M2 / "frozen/A1/addenda/AW02c"; g = json.loads((Z / "starts/AW02c.json").read_bytes()); OLD = dict(admission="A0", admission_map="map-AW02", build="B0", program="FZ-AW02")
    P = {"planted: no backslash": ARMS["runs-macro"].replace(" && p[n] != '\\\\'", "")}; images = {a: shop.link(shop.units(g, t), a.replace(" ", "")) for a, t in {**ARMS, **P}.items()}
    S = ['q"q', '"', '""', "b\\b", "\\", "l\nl", "\t\r\f\b", "\x01\x1f\x0b", "d\x7f", "\u00e9\u2028\U0001d53d", 'x\u00e9"\\\n\x02\u2028y', "p" * 299 + '"', '"' + "p" * 600, '"' * 700, "\x02" * 700, "w" * 1200, ""] + [chr(c) for c in range(1, 128)] + ["a" + chr(c) + "b" + chr(c) for c in range(1, 128)]
    jobs = [(s, k, o) for s in S for k in ("admission", "program") for o in B.OBSERVERS]
    def one(j):
        s, k, o = j; d = json.loads(json.dumps(g)); d["context"][k] = s; w = (Z / ("streams/AW02c-%s.jsonl" % o)).read_text(encoding="utf-8").replace(json.dumps(OLD[k]), json.dumps(s, ensure_ascii=False)).encode()
        x = B.wire(d, o); return b"\\" in w, {a: B.child(p, x)[:3] == (0, w, "") for a, p in images.items()}
    n = collections.Counter(); bad = 0
    for esc, got in pool.map(one, jobs):
        for a, ok in got.items(): n[a, "escapes" if esc else "no escapes", "as expected" if ok else "DIFFERENT"] += 1; bad += (not ok) and a in ARMS
    for k, v in sorted(n.items()): print("%5d  %-22s %-10s %s" % (v, *k))
print("seconds %.0f" % (time.time() - began)); sys.exit(bool(bad))
