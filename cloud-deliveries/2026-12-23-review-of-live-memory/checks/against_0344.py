"""mine.py against 0344's model.py on the same documents that against.py gives the evaluator, so all three are compared.
against_0344.py FOLDER_OF_0344 FROM COUNT"""
import collections, json, random, re, sys, threading
sys.path.append(sys.argv[1])
from model import Model
from mine import Run
from drawn import Draw, Loop, document
from against import grants
sys.setrecursionlimit(10**7); threading.stack_size(1 << 29)
def main():
    first, count = int(sys.argv[2]), int(sys.argv[3]); n = collections.Counter(); bad = 0; events = checks = 0
    for seed in range(first, first + count):
        d = (Loop if "--loops" in sys.argv else Draw)(seed); r = random.Random(~seed)
        doc = document(d.document, dict(W=r.choice([120, 120, 250, 250, 500]), C=2000, L=10**6)); m = Run(doc); todo = [doc]
        for g, s in grants(d.document, m, r, doc["grant"]["W"]): todo.append(document(d.document, g, s, selection=r.choice(m.events)["site"]))
        for doc in todo:
            a = Run(doc)
            if a.end == "missing-grant": n["missing grant (0344 has no answer)"] += 1; continue
            b = Model(doc).run(); n[a.end] += 1
            live = lambda f: [{k: v for k, v in x.items() if k != "phase"} for x in f if isinstance(x, dict)]
            def name(x): return "formed:%d" % x[1] if isinstance(x, tuple) else {"doc:" + doc["builtin_pool"][0]: "empty", "doc:" + doc["builtin_pool"][1]: "none"}.get("doc:" + x, "doc:" + x)
            same = lambda x: {"doc:" + doc["builtin_pool"][0]: "empty", "doc:" + doc["builtin_pool"][1]: "none"}.get(x, x)
            A = (a.end, a.largest, [a.w, a.c], [(list(e["site"]), list(e["req"]), [e["live"]] if e["live"] else [], [name(x) for x in e["operands"]]) for e in a.events if e["kind"] != "entry"])
            B = (b["outcome"], b["peak"], b["paid"], [(e["site"], e["quote"], live(e["fragments"]), [same(x) for x in e["operands"]]) for e in b["events"] if e["row"] != "entry"])
            events += len(a.events); checks += sum(e["live"] is not None for e in a.events)
            if A != B:
                bad += 1
                if bad < 4: print("DIFFERENCE", seed, A[:3], B[:3], [x for x in zip(A[3], B[3]) if x[0] != x[1]][:1])
    print(json.dumps(dict(drawn=count, first=first, runs=sum(n.values()), events=events, live_checks=checks, outcomes=n, differences=bad)))
    return bool(bad)
if __name__ == "__main__":
    c = []; t = threading.Thread(target=lambda: c.append(main())); t.start(); t.join(); sys.exit(c[0] if c else 3)
