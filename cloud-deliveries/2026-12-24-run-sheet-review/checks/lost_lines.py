"""lost_lines.py TOOLDIR TREE EVALUATOR : in genuine records take one line away, or double it. How often does the tool still say finished?
Every start of editions 1 to 3's kept program suites and of edition 3's set, observer ordinary, records up to 400 lines."""
import collections, json, pathlib, runpy, subprocess, sys, concurrent.futures as cf
sys.dont_write_bytecode = True; P = pathlib.Path; tool, tree, ev = sys.argv[1:]; sys.path.insert(0, tool); import run_sheet as r
m = runpy.run_path(tree + "/reference/ocaml/run.py"); docs = {}
for s, (gen, _) in m["SUITES"].items():
    for n, obs, *a in gen({}):
        if a[0] == "program": docs[bytes.fromhex(a[1])] = s + " " + n
for f in sorted(P(tree, "compiler/m2/editions/E3/tests/documents").glob("*.json")): docs[f.read_bytes()] = "E3 " + f.stem
def word(raw, rec):
    s = {"observer": "ordinary", "exit": 0, "stopped": None, "taken": len(raw), "start": r.mark(raw)}; return r.verdict(s, {"start": raw, "record": rec, "stderr": b""})[0]
def go(x):
    raw, name = x; c = collections.Counter(); ex = {}
    p = subprocess.run([ev, r.key(raw), "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True); L = p.stdout.splitlines(True)
    if p.returncode or not 1 < len(L) <= 400: return c, ex
    assert word(raw, p.stdout) == "finished", name; D = [json.loads(l) for l in L]
    for i, d in enumerate(D):
        a, b = d.get("committed_prefix_before"), d.get("committed_prefix_after")
        pays = "the end" if i == len(L)-1 else "no numbers" if a is None or b is None else "pays nothing" if a == b else "pays, and nothing paid after it" if not any(e.get("committed_prefix_before") is not None for e in D[i+1:]) else "pays"
        for how, rec in (("lost", L[:i]+L[i+1:]), ("twice", L[:i+1]+L[i:])):
            k = (how, pays, word(raw, b"".join(rec))); c[k] += 1; ex.setdefault(k, f"{name}, line {i+1} of {len(L)}, {d['kind']}")
    return c, ex
C = collections.Counter(); X = {}
with cf.ProcessPoolExecutor(4) as e:
    for c, x in e.map(go, docs.items(), chunksize=16): C += c; [X.setdefault(k, v) for k, v in x.items()]
for k, v in sorted(C.items()): print(f"{v:7} {' | '.join(k)}    e.g. {X[k]}")
