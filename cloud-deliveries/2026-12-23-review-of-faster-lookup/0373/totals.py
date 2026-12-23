"""The author's totals from the raw rows; the frontiers on the evaluators; the draft build against archived records and the base's old suites. argv[1]: unpacked archives"""
import sys, json, hashlib, collections, glob
from common0373 import *; import certs as c
sys.set_int_max_str_digits(0); A = sys.argv[1] + "/"
for f in ("library", "checkers"):
    t = collections.defaultdict(lambda: [0, 0, 0, 0, 0]); allsame = True
    for l in open(A + f):
        x = json.loads(l); q = t[x["kind"]]; q[0] += 1; q[1] += x["old"]["cost"][0]; q[2] += x["new"]["cost"][0]; q[3] += x["new"]["cost"][0] > x["old"]["cost"][0]; q[4] += x["old"]["value"] == x["new"]["value"] and x["old"]["status"] == x["new"]["status"] == "return"
    s = [sum(q[i] for q in t.values()) for i in range(5)]
    print(f, "rows", s[0], "W old", s[1], "new", s[2], "saved %.1f%%" % (100 - 100 * s[2] / s[1]), "new dearer", s[3], "same answer", s[4])
    print("   dearer by kind", {k: q[3] for k, q in t.items() if q[3]}, "| saved % by kind", {k: round(100 - 100 * q[2] / q[1], 1) for k, q in t.items()})
g = [json.loads(l) for l in open(A + "break-even")]; g = [x for x in g if "old" in x]
for h in ("nmul", "ladder", "frac_rem"):
    r = [x for x in g if x["helper"] == h]; lo = [x for x in r if x["new"][0] > x["old"][0]]
    print(h, "complete", len(r), "new dearer", len(lo), "of these with a zero factor", sum(x["a"] * x["b"] == 0 for x in lo), "dearer in C too", sum(x["new"][1] > x["old"][1] for x in lo))
x, o, e = ref.run(DRAFT, load(D + "NEW-START.json")); print("draft records of NEW-START equal the archived ones", hashlib.sha256(o).hexdigest() == hashlib.sha256(open(A + "reader-new-records.jsonl", "rb").read()).hexdigest())
n = same = 0; kinds = collections.Counter()
for p in sorted(glob.glob(S + "/base/reference/ocaml/*program-starts.json")):
    for s in load(p):
        for ob in ("ordinary", "linked-exact"):
            a, b = ref.run(BASE, s, ob), ref.run(DRAFT, s, ob); n += 1; same += a == b; kinds[a[0]] += 1
print("base's old program starts on both evaluators", n, "equal output, message and exit", same, "exit codes", dict(kinds))
x4 = load(D + "NEW-START.json"); x4["context"]["descriptors"]["profile"] = "a3b-pair"
print("BASE on a new program:", ref.run(BASE, load(D + "NEW-START.json"))[::2], "| profile a3b-pair:", ref.run(BASE, x4)[::2], "| draft with a3b-pair:", ref.run(DRAFT, x4)[::2])
def scal(b):
    a = 1 << (b - 1); M = lambda v: ((c.z(v),),); return (1, 1, M(a), M(a), M(1), M(1), M(1), M(1), M(a), ())
for exe, prof, doc, b in ((BASE, "a3b-pair", old("snf"), 212603), (BASE, "a3b-pair", old("snf"), 212604), (DRAFT, "a4-pair", new("snf"), 285528), (DRAFT, "a4-pair", new("snf"), 285529)):
    try: q = run(exe, start(doc, scal(b), prof, 10**7, 10**7), timeout=200); print("snf 1x1 width", b, prof, q["kind"], str(q["value"])[:90], q["W"], flush=True)
    except Exception as ex: print("snf 1x1 width", b, prof, type(ex).__name__, flush=True)
