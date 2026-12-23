"""Own recount of the delivered package, own wrong packages against its checker, and single-line deletions in the checker.
usage: python3 -B check_package.py PACKAGE_DIR SCRATCH   (the package is copied; the original is only read)"""
import copy, hashlib, itertools, json, re, shutil, subprocess, sys
from pathlib import Path
SRC, TMP = Path(sys.argv[1]), Path(sys.argv[2])
raw = json.loads((SRC / "EXAMPLES.json").read_text())
# --- recount: graphs as 0/1 adjacency matrices; mask bit k is pair k in lexicographic order
def matrices(n):
    free = [(i, j) for i in range(n) for j in range(n) if i < j]
    for bits in itertools.product((0, 1), repeat=len(free)):
        A = [[0] * n for _ in range(n)]
        for (i, j), b in zip(free, bits): A[i][j] = A[j][i] = b
        yield sum(b * 2 ** k for k, b in enumerate(bits)), A
def tri(A):  # number of closed walks of length 3, divided by 6
    n = len(A); return sum(A[i][j] * A[j][k] * A[k][i] for i in range(n) for j in range(n) for k in range(n)) // 6
def recount(recs):
    bad = []
    for r, ns in zip(recs, ((3,), (1, 2, 3), (1, 2, 3), (1, 2, 3))):
        want = {(n, m): (sum(map(sum, A)) // 2, [sum(x) for x in A], tri(A)) for n in ns for m, A in matrices(n)}
        got = [((x["n"], x["mask"]), (x["edges"], x["degrees"])) for x in r["rows"]]
        if sorted(k for k, _ in got) != sorted(want): bad.append(r["id"] + ": rows are not the domain once each")
        bad += [r["id"] + ": row %s" % (k,) for k, v in got if k not in want or v != want[k][:2]]
        if r["id"] == "C": a = {"count": sum(v[0] == 1 for v in want.values())}
        if r["id"] == "M": k = min(k for k, v in want.items() if v[2]); a = {"n": k[0], "mask": k[1]}
        if r["id"] == "U": a = {"cases": len(want), "holds": all(sum(v[1]) == 2 * v[0] for v in want.values())}
        if r["id"] == "T": a = {"counts": {str(n): [sum(k[0] == n and v[0] == e for k, v in want.items()) for e in range(n * (n - 1) // 2 + 1)] for n in ns}}
        if a != r["result"]: bad.append(r["id"] + ": result")
    return bad
print("rows per package", [len(r["rows"]) for r in raw], "sum", sum(len(r["rows"]) for r in raw), "| recount faults:", recount(raw))
x = copy.deepcopy(raw); x[0]["rows"][3]["degrees"] = [1, 1, 2]; x[2]["result"]["cases"] = 12; print("  planted: ", recount(x))
print("one-edge graphs on 3 vertices:", sum(sum(map(sum, A)) == 2 for _, A in matrices(3)), "| on 1, 2 or 3 vertices together:", sum(sum(map(sum, A)) == 2 for n in (1, 2, 3) for _, A in matrices(n)))
same = [k for k in raw[0] if k not in ("id", "question", "kind", "rows", "result", "provenance") and all(r[k] == raw[0][k] for r in raw)]
print("fields with one value in all four packages:", same)
# --- wrong packages of my own
W = TMP / "copy"; shutil.rmtree(W, ignore_errors=True); shutil.copytree(SRC, W); [p.chmod(0o644) for p in W.iterdir()]
sys.path.insert(0, str(W)); import checker
def pk(i, f): r = copy.deepcopy(raw[i]); f(r); return r
def setp(path, v):
    def f(r):
        for k in path[:-1]: r = r[k]
        r[path[-1]] = v
    return f
def swap_domain(r): r["rows"] = copy.deepcopy(raw[1]["rows"]); r["result"] = {"count": 4}
mine = {"count 4": pk(0, setp(["result", "count"], 4)), "count 3.0": pk(0, setp(["result", "count"], 3.0)), "count '3'": pk(0, setp(["result", "count"], "3")),
  "count true-ish edge": pk(0, setp(["rows", 1, "edges"], True)), "n true for 1": pk(1, setp(["rows", 0, "n"], True)), "mask 1.0": pk(0, setp(["rows", 1, "mask"], 1.0)),
  "minimum n=2": pk(1, setp(["result"], {"n": 2, "mask": 1})), "minimum, lower sizes left out": pk(1, lambda r: r.update(rows=[y for y in r["rows"] if y["n"] == 3])),
  "universal false": pk(2, setp(["result", "holds"], False)), "universal with 10 cases, one row out": pk(2, lambda r: (r["rows"].pop(), r["result"].update(cases=10))),
  "gap and repeat, count kept": pk(0, lambda r: r["rows"].__setitem__(1, copy.deepcopy(r["rows"][2]))), "table padded with 0": pk(3, setp(["result", "counts", "3"], [1, 3, 3, 1, 0])),
  "row swapped degrees": pk(0, setp(["rows", 1, "degrees"], [1, 0, 1])), "authenticated true": pk(0, setp(["provenance", "authenticated"], True)),
  "one-edge count over n<=3 (4), rows given": pk(0, swap_domain),
  "VALID rows reversed (order field unchanged)": pk(1, lambda r: r["rows"].reverse()),
  "VALID content, never run: typed by hand here": pk(0, lambda r: r.update(rows=[{"n": 3, "mask": m, "edges": sum(sum(a) for a in A) // 2, "degrees": [sum(a) for a in A]} for m, A in matrices(3)]))}
for k, r in mine.items(): print("  ", k, "->", checker.evaluate(r))
# --- each result the checker can accept: all small counts
print("counts 0..20 accepted for C:", [c for c in range(21) if checker.evaluate(pk(0, setp(["result", "count"], c))).startswith("PASS")])
# --- the published command rewrites the evidence before it is checked
ex = W / "EXAMPLES.json"; bad = copy.deepcopy(raw); bad[0]["result"]["count"] = 4; ex.write_text(json.dumps(bad))
one = subprocess.run([sys.executable, "-B", str(W / "checker.py")], capture_output=True, text=True)
steps = [subprocess.run([sys.executable, "-B", str(W / f)], capture_output=True, text=True).returncode for f in ("generate.py", "checker.py", "test_model.py")]
print("delivered file damaged (count 4): checker alone exit", one.returncode, "| published command, three steps exit", steps, "| file is the delivered one again:", ex.read_bytes() == (SRC / "EXAMPLES.json").read_bytes())
# --- delete one refusal at a time from the checker; does any of the 20 controls or 4 examples notice?
src = (SRC / "checker.py").read_text().split("\n"); silent = []; tried = 0
for i, line in enumerate(src):
    m = re.match(r'( +)return "([a-z-]+)"$', line)
    if not m: continue
    tried += 1; t = src[:]; t[i] = m[1] + "pass"; (W / "checker.py").write_text("\n".join(t))
    a = subprocess.run([sys.executable, "-B", str(W / "checker.py")], capture_output=True).returncode; b = subprocess.run([sys.executable, "-B", str(W / "test_model.py")], capture_output=True).returncode
    if a == 0 and b == 0: silent.append((i + 1, m[2]))
def alter(old, new):
    s = (SRC / "checker.py").read_text(); assert s.count(old) == 1, old; (W / "checker.py").write_text(s.replace(old, new))
    return [subprocess.run([sys.executable, "-B", str(W / f)], capture_output=True).returncode for f in ("checker.py", "test_model.py")]
print("refusal lines removed one at a time:", tried, "| not noticed by the 20 controls:", silent)
print("universal always true:", alter("universal=universal and (sum(ds)==2*e)", "universal=True"))
print("result of U never compared:", alter('    if not same(r["result"],answer):', '    if kind!="bounded-universal" and not same(r["result"],answer):'))
print("result of C never compared:", alter('    if not same(r["result"],answer):', '    if kind!="count" and not same(r["result"],answer):'))
print("min replaced by max over triangles:", alter("min(triangles)", "max(triangles)"))
print("types of edges and degrees loose:", alter('if not same(row["edges"],e) or not same(row["degrees"],ds):', 'if row["edges"]!=e or row["degrees"]!=ds:'))
print("wrong count rule (edges<=1) in checker, delivered C must refuse:", alter("counts[3][1]", "sum(counts[3][:2])"))
# --- hashes
ok = 0; rows = re.findall(r"^\| (\S+) \| ([0-9a-f]{64}) \|$", (SRC / "CITATION.md").read_text(), re.M)
h = lambda f: hashlib.sha256((SRC / f).read_bytes()).hexdigest()
print("CITATION table:", len(rows), "rows, equal:", [f for f, d in rows if h(f) == d], "different:", [f for f, d in rows if h(f) != d])
o = json.loads((SRC / "OUTPUT_BINDINGS.json").read_text())["files"]
print("OUTPUT_BINDINGS:", len(o), "rows, different:", [f["path"] for f in o if h(f["path"]) != f["sha256"] or (SRC / f["path"]).stat().st_size != f["bytes"]], "| not bound:", sorted({p.name for p in SRC.iterdir()} - {f["path"] for f in o}))
print("files not in the CITATION table:", sorted({p.name for p in SRC.iterdir()} - {f for f, _ in rows}))
log = re.findall(r"^([0-9a-f]{64})  (\S+)$", (SRC / "CHECK.log").read_text(), re.M); print("CHECK.log:", len(log), "digests, different:", [f for d, f in log if h(f) != d])
