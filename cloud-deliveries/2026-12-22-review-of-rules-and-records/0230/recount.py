"""Sums of the report's table from its two count files, input and output bindings, and the size claims. usage: recount.py DOT_0230_DIR"""
import hashlib, itertools, json, pathlib, subprocess, sys
import kit
d = pathlib.Path(sys.argv[1]); repo = kit.HERE.parents[2]
c = {**json.load(open(d / "COUNTS.json")), **json.load(open(d / "SUPPLEMENT-COUNTS.json"))}
total = lambda k: sum(g["counts"].get(k, 0) for g in c.values())
said = {"checks": 75654, "outcome:return": 11674, "outcome:cut": 61431, "outcome:failure": 1566, "outcome:guard-failure": 122, "outcome:host": 861, "record:commit": 287067, "record:quote": 348785,
        "head:hit": 3734, "head:miss": 4478, "record:subject-cut": 16474, "self_tail": 1752, "sample:paid": 62077, "sample:zero": 13577}
for k, v in said.items(): print("%-22s report %7d mine %7d %s" % (k, v, total(k), "ok" if v == total(k) else "DIFFERS"))
print("largest W, C:", *(max(g["counts"][k] for g in c.values()) for k in ("largest_fullW", "largest_fullC")))
ok = missing = wrong = 0
for f in json.load(open(d / "INPUT_BINDINGS.json"))["files"]:
    r = subprocess.run(["git", "-C", str(repo), "show", f["commit"] + ":" + f["path"]], capture_output=True)
    if r.returncode: missing += 1
    elif hashlib.sha256(r.stdout).hexdigest() == f["sha256"]: ok += 1
    else: wrong += 1
print("input bindings: equal %d, wrong %d, commit or path not in this clone %d" % (ok, wrong, missing))
b = json.load(open(d / "OUTPUT_BINDINGS.json")); b = b.get("files", b.get("outputs", b)); good = [hashlib.sha256((d / f["path"]).read_bytes()).hexdigest() == f["sha256"] for f in b]
print("output bindings: equal %d of %d" % (sum(good), len(good)))
# Size of the matcher plan, counted on a plan that I build here: one step for a tag, one for a slot, one at the end of a chain, one for "next row" and one for the body.
def rows(n, k, d): return sum(1 for _ in range(n) for _ in range(k) for _ in range(2 * d + 1)) + 2 * n + 1  # and one failure exit
worst = max(rows(n, k, d) / (n * k * (d + 1)) for n in range(1, 13) for k in range(1, 9) for d in range(0, 9)); least = min(rows(n, k, d) / (n * k * (d + 1)) for n in range(1, 13) for k in range(1, 9) for d in range(0, 9))
print("matcher steps / nk(d+1), n<13 k<9 d<9: from %.2f to %.2f" % (least, worst))
def cloned(n, k, d): return 1 if n == 0 else k * (2 * d + 1) + 1 + k * (d + 1) * cloned(n - 1, k, d)  # a [] pattern can fail at d tags and at the empty test
for n, k, dd in ((1, 1, 1), (4, 1, 1), (8, 1, 1), (4, 2, 2), (8, 2, 2)): print("n=%d k=%d d=%d: one next row %d, rows copied at each failure %d" % (n, k, dd, rows(n, k, dd), cloned(n, k, dd)))
# m analyses side by side on fields of one input: the number of histories, from the reference.
from cases import A
for m in (1, 2, 3):
    e = ["t", *(["of", ["get", ["l", "p"], ["k", i]], "a", [[1, "y", ["k", 1]], [0, "z", ["k", 0]]], None] for i in range(m))]; found = set()
    for fields in itertools.product((A(0), A(1), 7), repeat=m):
        r = kit.go(kit.build("H", dict(d=("root", ["p"], e)), ("t", *fields))); assert r["code"] == 0
        found.add(tuple(str(x["selection"].get("position", x["selection"]["kind"])) for x in r["rows"] if x.get("transition") == "analysis-select"))
    print("tuple of %d two-way analyses: %d histories, 2^m = %d, 3^m = %d" % (m, len(found), 2 ** m, 3 ** m))
# One child in both positions of a primitive (E:15), nested: m+1 written sites.
for m in (1, 2, 5, 10):
    doc = kit.build("D", dict(d=("root", ["p"], ["k", 1])), 0); lit = doc["program"]["definitions"]["d"]["sites"]["n0"]
    doc["program"]["definitions"]["d"].update(sites={**{"n%d" % i: ["prim", "sub", ["n%d" % (i + 1)] * 2] for i in range(m)}, "n%d" % m: lit})
    doc["grant"].update(W=10 ** 6, C=10 ** 6); r = kit.go(doc); e = [x for x in r["rows"] if x["kind"] == "private-event"]
    print("shared operand, %d written sites: result %s, %d literal reads, %d primitive events" % (m + 1, r["end"]["projection"]["result"], sum(x["event"] == "literal" for x in e), sum(x["event"] not in ("literal", "entry") for x in e)))
