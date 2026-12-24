"""Put programs 23 and 24 on the shelf of a tree: python3 shelf.py TREE 23|24 (one call for each; words of pages are patches of their own)."""
import sys, json, hashlib, re
from pathlib import Path
from progs import refute, sos
import questionsA as qa, questionsB as qb, sat
root, which = Path(sys.argv[1]) / "examples", sys.argv[2]
sha = lambda b: hashlib.sha256(b).hexdigest(); dump = lambda x: (json.dumps(x, ensure_ascii=False) + "\n").encode()
def rows(name, xs, last=False): return f'      "{name}": [\n' + ",\n".join("        " + json.dumps(x) for x in xs) + "\n      ]"
def file23(F, S, g): return ('{\n  "data": {\n    "question": {\n' + rows("clauses", F) + '\n    },\n    "evidence": {\n' + rows("steps", [list(s) for s in S]) + '\n    }\n  },\n  "grant": ' + json.dumps(g) + "\n}\n").encode()
def file24(P, W, g): return ('{\n  "data": {\n    "question": {\n      "polynomial": ' + json.dumps([list(t) for t in P]) + '\n    },\n    "evidence": {\n' + rows("squares", [[w, [list(t) for t in q]] for w, q in W]) + '\n    }\n  },\n  "grant": ' + json.dumps(g) + "\n}\n").encode()
if which == "23":
    name, kind, prog = "23-refutation", "refutation", refute
    F = qa.colour(6, qa.WHEEL, 3); S = sat.refute(F); assert sat.check(F, S) is None
    bad = [(c, list(h)) for c, h in S]; bad[2][1].pop(); wrong = sat.check(F, bad); assert wrong == len(F) + 2
    G = qa.ramsey(6); T = sat.refute(G)
    g = {"W": 100000, "C": 10000}; inputs = [file23(F, S, g), file23(F, bad, g), file23(G, T, g)]
else:
    name, kind, prog = "24-never-negative", "squares", sos
    t = lambda p, n: [list(x) for x in qb.cut(p, n)]; x, y, z = qb.X[:3]; q = {n: (n_, p, W) for n, n_, p, W in qb.B}
    tw = 2*(x**2+y**2+z**2-x*y-y*z-z*x); M = q["Motzkin's polynomial times x²+y²+1, four times"]
    g = {"W": 300000, "C": 30000}
    inputs = [file24(t(tw, 3), [(1, t(x-y, 3)), (1, t(y-z, 3)), (1, t(z-x, 3))], g), file24(t(M[1], 2), [(w, t(p, 2)) for w, p in M[2]], g), file24(t(x**2-2*x, 1), [(1, t(x-1, 1)), (-1, t(qb.lift(1), 1))], g)]
d = root / name; d.mkdir(exist_ok=True); p = dump(prog); (d / "program.json").write_bytes(p)
for i, b in enumerate(inputs, 1): (d / f"input-{i}.json").write_bytes(b)
# the answers, from a run
import importlib.util
spec = importlib.util.spec_from_file_location("shelfrun", root / "run.py"); run = importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
ans = []
for i, b in enumerate(inputs, 1):
    doc, raw, claim = run.make_start(json.loads(p), kind, json.loads(b), "a4-pair")
    import os; from pathlib import Path as P; ev = P(os.environ["S"]) / "loom-linux/evaluator"
    out, err, rc, caps, sec = run.acquire(ev, sha(ev.read_bytes()), "/tmp/two-cert.lock", doc, raw); assert not rc and not caps, (rc, caps, err[:200])
    end, paid, _ = run.observe(out, doc); print(name, i, end, paid, len(out), round(sec, 2), run.meaning(end, claim)); ans.append({"input": f"input-{i}.json", "sha256": sha(b), "ending": end, "paid": paid})
a = (json.dumps(ans, ensure_ascii=False, indent=2) + "\n").encode(); (d / "answers.json").write_bytes(a)
cat = json.loads((root / "catalogue.json").read_text()); cat = [r for r in cat if r["name"] != name] + [{"name": name, "kind": kind, "program_sha256": sha(p), "answers_sha256": sha(a), "profile": "a4-pair"}]
cat.sort(key=lambda r: r["name"]); c = (json.dumps(cat, ensure_ascii=False, indent=2) + "\n").encode(); (root / "catalogue.json").write_bytes(c)
r = (root / "run.py").read_text(); r = re.sub(r"CAT_SHA = '[0-9a-f]{64}'", f"CAT_SHA = '{sha(c)}'", r); (root / "run.py").write_text(r)
