"""Do all writers write the same? python3 -B bytes.py NEW_FOLDER REF WHAT [FROM TO] [--workers N] [--development] [--cc 'COMPILER OPTION...']
WHAT: editions (all start files under compiler/m2/editions), frozen (all starts under compiler/m2/frozen), drawn FROM TO, plants FROM TO (drawn programs, writers with a fault).
Each program is built once and linked with each writer. Compared for both observers: exit, stdout, stderr and the live record, between the writers and with the evaluator."""
import collections, concurrent.futures as cf, hashlib, json, sys, time
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "shared")]
import build as B, draw
OUT, REF, WHAT = Path(sys.argv[1]), sys.argv[2], sys.argv[3]; began = time.time(); CC = sys.argv[sys.argv.index('--cc') + 1].split() if '--cc' in sys.argv else ['gcc']; MODE = 'development' if '--development' in sys.argv else 'production'
shop = B.Shop(OUT, CC[0], (*B.FLAGS, *CC[1:])); ARMS = B.arms()
if WHAT == "plants":  # each must be seen. The last two are the two dangers of the macro and of the piece copied at once.
    f, c = ARMS["runs-macro"], ARMS["clean-macro"]
    def e(t, a, b): assert t.count(a) == 1, (t.count(a), a); return t.replace(a, b)
    def turn(t):
        t = e(t, "static void available(", "static const char *next(const block *b,size_t *i) { if (!*i) return \"\"; --*i; return ((b->n.limbs[*i/32]>>(*i%32))&1u)?\"1\":\"0\"; }\nstatic void available(")
        return e(t, "for (size_t i=e->box->width;i--;) P(((e->box->n.limbs[i/32]>>(i%32))&1u)?\"1\":\"0\");", "for (size_t i=e->box->width;i;) P(next(e->box,&i));")
    ARMS = {"base": B.BASE, "(sound) the same argument, old macro": turn(B.BASE), "piece one byte short": e(f, "append(l, (const char *)p, n); p += n;", "append(l, (const char *)p, n ? n - 1 : 0); p += n;"),
            "clean: no closing quote": e(c, "(size_t)(end - first));\n        put(l, \"\\\"\");", "(size_t)(end - first));"),
            "DEL and above taken as signed": e(f, "p[n] >= 32", "(signed char)p[n] >= 32"),
            "macro takes sizeof": e(f, "append(l,(x),strlen((x)))", "append(l,(x),sizeof(x)-1)"),
            # an argument that moves the loop on: right with the old macro, which reads it once, wrong with the new one, which reads it twice
            "an argument with a side effect": turn(f)}
def docs():
    E = B.M2 / "editions"; Z = B.M2 / "frozen"
    if WHAT == "editions":
        for f in sorted(E.glob("E*/*/*.json")): yield f.relative_to(E).as_posix(), f.read_bytes()
    elif WHAT == "frozen":
        for f in sorted(Z.glob("**/starts/*.json")): yield f.relative_to(Z).as_posix(), f.read_bytes()
    else:
        for i in range(int(sys.argv[4]), int(sys.argv[5])): yield "drawn-%d" % i, B.raw(draw.document(i))
def one(job):
    name, d = job; group = name.split("/")[0] if WHAT != "frozen" else "frozen"; rows = []
    try: units = shop.units(d, mode=MODE); refused = ""
    except (ValueError, KeyError, TypeError, AssertionError) as e: refused = "%s: %s" % (type(e).__name__, str(e)[:44])
    refs = {o: B.ref.run(REF, d, o) for o in B.OBSERVERS}
    if refused: return [(name, group, o, "not compiled (%s); evaluator: %s" % (refused, B.ending(refs[o][1]) if refs[o][0] == 0 else "refuses"), True, True, []) for o in B.OBSERVERS]
    images = {}
    for a, text in ARMS.items():
        u = dict(units); t = u["m1_records.c"].decode(); assert t.endswith(B.BASE); u["m1_records.c"] = (t[:len(t) - len(B.BASE)] + text).encode(); images[a] = shop.link(u, hashlib.sha256((name + a).encode()).hexdigest()[:20])
    for o in B.OBSERVERS:
        try: w = B.wire(d, o)
        except ValueError as e: rows.append((name, group, o, "offer refused: " + str(e)[:40], True, True, [])); continue
        got = {a: B.child(p, w) for a, p in images.items()}; base = got["base"]; code, out, err = refs[o]
        differ = [a for a in got if got[a] != base]
        if base[0] == 0: kind = B.ending(base[1])
        else: kind = "exit %d: %s" % (base[0], base[2].strip().split(" at ")[0][:70])
        same = (base[0] == 0 and base[2] == "" and code == 0 and base[1] == out) or (code != 0 and base[0] != 0)
        if code != 0 and base[0] != 0: kind = "both refuse: " + kind
        rows.append((name, group, o, kind, same, not differ, differ, len(base[1]), b"\\" in base[1]))
    for p in images.values(): p.unlink()
    return rows
workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 3
with cf.ThreadPoolExecutor(workers) as pool: rows = [r for x in pool.map(one, docs()) for r in x]
seen = collections.Counter(a for r in rows for a in r[6])
if WHAT == "plants":
    ran = sum(len(r) > 7 for r in rows)
    for a in ARMS:
        if a != "base": print("planted: %-34s %d of %d runs differ" % (a, seen[a], ran))
    sys.exit(any((not seen[a]) != a.startswith("(sound)") for a in ARMS if a != "base"))
table = collections.Counter((r[1] if WHAT == "editions" else WHAT, r[3], "as the evaluator" if r[4] else "NOT as the evaluator") for r in rows if len(r) > 7)
no = collections.Counter((r[1] if WHAT == "editions" else WHAT, r[3]) for r in rows if len(r) <= 7)
for (g, k, s), n in sorted(table.items()): print("%5d runs  %-9s %-22s %s" % (n, g, s, k))
for (g, k), n in sorted(no.items()): print("%5d none  %-9s %s" % (n, g, k))
ran = [r for r in rows if len(r) > 7]
print("compiler", CC, MODE); print("writers", list(ARMS), "documents", len({r[0] for r in rows}), "runs of each writer", len(ran), "bytes", sum(r[7] for r in ran), "runs with a backslash", sum(r[8] for r in ran))
print("runs where a writer differs from the base:", dict(seen) or 0); print("base unlike the evaluator:", sorted({r[0] for r in ran if not r[4]})[:20]); print("seconds %.0f" % (time.time() - began))
sys.exit(bool(seen))
