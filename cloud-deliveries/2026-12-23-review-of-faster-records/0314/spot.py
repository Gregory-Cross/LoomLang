"""The main reviewer's own look at the decisive rows, not with the other scripts of this folder. python3 -B spot.py NEW_FOLDER REF
K034, K070: the two member names of subject_header for a tuple; F06: the obtained part of a get. All 200 start files, then add-this-one.json; both observers."""
import concurrent.futures as cf, sys, json
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path[:0] = [str(H.parent / "shared")]; import build as B
s = B.Shop(Path(sys.argv[1])); REF = sys.argv[2]; T = 'else if (b->kind==A1_TUPLE) { P("{\\"arity\\":"); N(b->arity); P(",\\"kind\\":\\"tuple\\"}"); }'; G = 'P(",\\"obtained_reference\\":"); ref(l,e->box);'
P = {"healthy": [], "K034": [("a1_analysis.h", T, T.replace("arity\\", "ariti\\", 1))], "K070": [("a1_analysis.h", T, T.replace("kind\\", "kynd\\", 1))], "F06": [("m1_records.c", G, 'P(",\\"obtained_reference\\":"); ref(l,e->box->id.pool?e->box:e->x);')]}
docs = [(f.name, f.read_bytes()) for f in sorted((B.M2 / "editions/E3").glob("*/*.json"))] + [("add-this-one", (H / "add-this-one.json").read_bytes())]
def one(j):
    n, d = j; r = {}
    try: im = {p: s.link(s.units(d, edits=e), n + p) for p, e in P.items()}
    except ValueError: return n, None
    for o in B.OBSERVERS:
        c, out, _ = B.ref.run(REF, d, o); w = B.wire(d, o)
        for p in P: g = B.child(im[p], w); r[p, o] = (g[0] == 0 and g[1] == out) if c == 0 else g[0] != 0
    [x.unlink() for x in im.values()]; return n, r
with cf.ThreadPoolExecutor(3) as pool: rows = list(pool.map(one, docs))
print("documents", len(rows), "compiled", sum(r is not None for _, r in rows))
for p in P: print(p, "unlike the evaluator:", sorted({n for n, r in rows if r and any(not v for (q, o), v in r.items() if q == p)}))
