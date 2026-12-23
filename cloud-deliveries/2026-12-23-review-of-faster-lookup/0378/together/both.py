"""The evaluator patch and the records patch together. usage: both.py NEW_FOLDER OLD_REF NEW_REF RECOMMENDED.patch bytes FROM TO | time ROUNDS
bytes: drawn documents (../draw.py), each run by the old and new evaluator and by a compiled program with the old and new writer; all four must agree.
time: the families of the records review; ms, lowest of ROUNDS, taking turns: evaluator old/new, compiled old/new (building the program isn't in it)."""
import collections, concurrent.futures as cf, hashlib, json, sys, time
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[1] / "shared"), str(H.parent)]
import importlib.util
def mine(n): s = importlib.util.spec_from_file_location("lookup_" + n, H.parent / (n + ".py")); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
compare = mine("compare"); sys.modules["compare"] = compare; corners = mine("corners"); del sys.modules["compare"]      # the compiler has a module of that name
import build as B, draw
out, old, new, patch, what = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
shop = B.Shop(out); W = {"old": B.BASE, "new": B.patched(patch)}; assert W["old"] != W["new"]
ev = lambda ref, d, o: compare.run(str(Path(ref).parent), d, o)
if what == "bytes":
    def one(item):
        name, d = item; rows = []
        try: units = {k: shop.units(d, w) for k, w in W.items()}
        except (ValueError, KeyError, TypeError, AssertionError) as e: units = None; why = type(e).__name__
        im = units and {k: shop.link(u, hashlib.sha256((name + k).encode()).hexdigest()[:20]) for k, u in units.items()}
        for o in B.OBSERVERS:
            a, b = ev(old, d, o), ev(new, d, o)
            if not im: rows.append(("not compiled, evaluator " + ("refuses" if a[0] else "answers"), a == b)); continue
            try: w = B.wire(d, o)
            except ValueError: rows.append(("offer refused", a == b)); continue
            x, y = (B.child(im[k], w) for k in ("old", "new"))
            rows.append((compare.kind(a) if not a[0] and not x[0] else "both refuse" if a[0] and x[0] else "evaluator exit %d, compiled exit %d: %s" % (a[0], x[0], x[2][:50]), a == b and x == y and (x[0] != 0 or x[1] == a[1])))
        for p in (im or {}).values(): p.unlink()
        return rows
    n = range(int(sys.argv[6]), int(sys.argv[7])); docs = [("d%d" % i, draw.document(i, [])) for i in n if i % 10 < 7] + ([(k, B.raw(v)) for k, v in corners.documents().items() if "branches" in k or "hash" in k or "scope" in k or "planned" in k] if n[0] == 0 else [])
    with cf.ThreadPoolExecutor(3) as ex: c = collections.Counter(r for rows in ex.map(one, docs) for r in rows)
    print(len(docs), "documents"); [print("%5d %s %s" % (v, "all four agree" if k[1] else "DIFFER", k[0])) for k, v in sorted(c.items())]
else:
    src = (Path(sys.argv[7]) if sys.argv[7:] else H).read_text(); g = {"B": B}
    exec(src[src.index("def doc("):src.index("shop = B.Shop")], g)
    for name, d in g["FAMILIES"].items():
        b = B.raw(d); w = B.wire(d, "ordinary"); im = {k: shop.link(shop.units(d, t), name + k) for k, t in W.items()}; best = collections.defaultdict(lambda: 9e9); first = None
        for _ in range(int(sys.argv[6])):
            for k, f in (("evaluator old", lambda: ev(old, b, "ordinary")[1]), ("evaluator new", lambda: ev(new, b, "ordinary")[1]), ("compiled old", lambda: B.child(im["old"], w)[1]), ("compiled new", lambda: B.child(im["new"], w)[1])):
                t = time.perf_counter(); r = f(); best[k] = min(best[k], (time.perf_counter() - t) * 1000); first = first or r; assert r == first, (name, k)
        print("%-10s" % name, " ".join("%s %.1f" % x for x in best.items()), "ms; %d bytes, equal in all four" % len(first), flush=True)
