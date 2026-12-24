"""Writes the start documents that the two pages name. usage: starts.py FOLDER_PAGE_A FOLDER_PAGE_C"""
import sys, json, random, pathlib, os; sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "a599"))
from loomkit import start
import rivals, jobs12, mont, mul, jobs as A
from measure12 import adata, ANAME
def put(folder, name, doc):
    doc["batch"], doc["start"], doc["grant"] = "rivals", name, {"W": 10**9, "C": 10**9}; (pathlib.Path(folder) / (name + ".json")).write_text(json.dumps(doc, separators=(",", ":"), ensure_ascii=False) + "\n")
a, c = sys.argv[-2:]; pick = lambda R, job, name: next(r for r in R[job] if r[0] == name)
for job, name, short in (("digits10", "tens by doubling", "digits-3"), ("digits10", "double the decimal digits, case digits", "digits-3-chain"), ("powmod", "squares on chains", "power-3-chain"), ("testset", "powers from the top", "set-3"), ("testset", "a tree, one path new", "set-3-tree"),
                         ("member", "the set as a tuple of 0 and 1", "member-3"), ("gcd", "double and subtract", "gcd-3"), ("dot", "add x as often as y says", "dot-3"), ("isqrt", "digits of base 4, the rest by hand on chains", "root-3"), ("lex", "one comparison", "order-3"), ("powmod", "e times b", "power-3")):
    _, p, f = pick(rivals.R3, job, name); put(a, short, start(p, jobs12.form(job, f, adata(job, 32)), "a3b-pair"))
for job, name, short in (("isqrt", "one step of Newton for four digits", "root-4"),):
    _, p, f = pick(rivals.R4, job, name); put(a, short, start(p, jobs12.form(job, f, adata(job, 32)), "a4-pair"))
for job, short in (("digits10", "digits-4"), ("powmod", "power-4"), ("testset", "set-4"), ("gcd", "gcd-4"), ("dot", "dot-4"), ("member", "member-4")):
    put(a, short, A.build(ANAME.get(job, job), 32, "B4")[0])
r = random.Random(64); x, y = (r.getrandbits(64) | 1 << 63 | 1 for _ in "ab"); put(c, "product-4", start(mul.E4, (x, y), "a4-pair")); put(c, "product-3", start(mul.E3, (x, y), "a3b-pair"))
r = random.Random(24); m = r.getrandbits(24) | 1 << 23 | 1; b = r.randrange(1, m); e = r.getrandbits(24) | 1 << 23
print("product", x, y, x*y, "power", b, e, m, pow(b, e, m))
put(c, "power-4", start(rivals.R4["powmod"][0][1], (b, e, m), "a4-pair")); put(c, "power-3", start(mont.P4, (b, e, m), "a3b-pair"))
