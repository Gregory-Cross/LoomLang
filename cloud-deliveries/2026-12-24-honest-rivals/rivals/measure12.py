"""All four of each job on A's own data: A's old program (edition 3), A's new one (edition 4), mine for 3 and for 4, and what another form of the input costs.
usage: measure12.py EVALUATOR 8,16,32 > rows.jsonl"""
import sys, json, os
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "a599"))
from concurrent.futures import ThreadPoolExecutor
from loomkit import start, run
import rivals, jobs12, jobs as A
ev, NS = (sys.argv[1], [int(x) for x in sys.argv[2].split(",")]) if __name__ == "__main__" else (None, [])
ANAME = {"isqrt": "sqrt", "member": "membership"}
def tup(v): return v if type(v) is int else tuple(map(tup, v))
def adata(job, n):                     # A's data, as my jobs12 writes them
    v3, _ = A.case(ANAME.get(job, job), n, False)
    if job in ("ones", "parity"): return (sum(b << i for i, b in enumerate(v3)), n)
    if job == "testset": return (sum(b << i for i, b in enumerate(v3[0])), v3[1], n)
    if job == "member": return (v3[0], v3[1], n)
    if job == "lex": return (*(sum(b << (n-1-i) for i, b in enumerate(x)) for x in v3), n)
    return tuple(v3) if job in ("gcd", "powmod") else v3 if type(v3) is int else v3 if job != "dot" else (v3[0], v3[1])
def conv(name, x): return ("form", name, rivals.CONVERTERS[name], x, None)
def forms(job, f, d):                  # programs that make this form out of A's own input: list of lists
    lo, hi = jobs12.lo, jobs12.hi; bits = jobs12.bitsof
    if job == "gcd" and f == "chain": return {"number": [("number to chain", d[0]), ("number to chain", d[1])]}
    if job == "powmod" and f == "chain": return {"number": [("number to chain", d[0]), ("number to chain, highest first", d[1]), ("number to chain", d[2])]}
    if job == "powmod" and f == "chain-e": return {"number": [("number to chain, highest first", d[1])]}
    if job in ("isqrt", "digits10") and f in ("chain", "chain-hi"): return {"number": [("number to chain, highest first", d)]}
    if job in ("ones", "parity"):
        return {"chain": {"tuple": [("tuple to chain", tuple(bits(*d)))], "number": [("number to chain", d[0])]}, "num+": {"tuple": [("tuple to number", tuple(bits(*d)))]}}.get(f, {})
    if job == "testset": return {"tree": {"tuple": [("tuple to tree", tuple(bits(d[0], d[2]))), ("number to chain, highest first", d[1])]}, "num": {"tuple": [("tuple to number", tuple(bits(d[0], d[2])))]}}.get(f, {})
    if job == "member": return {"num": {"tuple": [("tuple of members to number, edition 4", tuple(d[0]))]}, "linked": {"tuple": [("tuple to linked", tuple(d[0]))]}}.get(f, {})
    if job in ("reverse", "max") and f == "linked": return {"tuple": [("tuple to linked", tuple(d))]}
    if job == "dot": return {"linked2": {"tuple": [("tuple to linked", tuple(d[0])), ("tuple to linked", tuple(d[1]))]}, "linked+chain": {"tuple": [("tuple to linked", tuple(d[0])), ("tuple to linked", tuple(d[1]))] + [("number to chain", y) for y in d[1]]}}.get(f, {})
    if job == "lex":
        t = [tuple(bits(x, d[2])[::-1]) for x in d[:2]]
        return {"num": {"tuple": [("tuple to number, highest first", x) for x in t]}, "chain-hi": {"tuple": [("tuple to chain", x[::-1]) for x in t]}}.get(f, {})
    return {}
T = []
for job in rivals.R3:
    for n in NS:
        for arm in ("A3", "B4"): T.append(("A", job, n, arm, None, None))
        for ed, R in ((3, {j: v + rivals.SPECIAL.get(j, []) for j, v in rivals.R3.items()}), (4, rivals.R4)):
            for row in R[job]: T.append(("mine", job, n, ed, row, None))
def one(t):
    who, job, n, arm, row, _ = t; d = adata(job, n)
    if who == "A":
        doc, want = A.build(ANAME.get(job, job), n, arm); doc["batch"], doc["start"] = "good-for", "run"
        g = run(ev, doc, 60); return dict(job=job, n=n, who="A", edition=int(arm[1]), name="A's " + ("old" if arm == "A3" else "new"), form="number" if arm == "B4" and job in ("ones", "parity", "testset", "member", "lex") or job in ("gcd", "powmod", "isqrt", "digits10") else "tuple", ok=str(g["answer"]) == str(want), **g)
    name, prog, f = row; prof = "a3b-pair" if arm == 3 else "a4-pair"
    g = run(ev, start(prog, jobs12.form(job, f, d), prof), 60); ok = str(g["answer"]) == jobs12.show(jobs12.reader(job, name)(d)); making = {}
    for src, cs in forms(job, f, d).items():
        s = [0, 0, 0, 0]
        for c, x in cs:
            h = run(ev, start(rivals.CONVERTERS[c], x, prof if c != "tuple of members to number, edition 4" else "a4-pair"), 60); s = [a + b for a, b in zip(s, (h["work"], h["construction"], h["lines"], h["bytes"]))]
        making[src] = s
    return dict(job=job, n=n, who="mine", edition=arm, name=name, form=f, ok=ok, making=making, **g)
if __name__ == "__main__":
  with ThreadPoolExecutor(3) as ex:
      for r in ex.map(one, T): r["answer"] = str(r["answer"])[:60]; print(json.dumps(r, ensure_ascii=False), flush=True)
