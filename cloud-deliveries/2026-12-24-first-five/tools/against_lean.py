"""against_lean.py REPOSITORY EVALUATOR [a4-pair]: programs 01 to 05 on the evaluator and in Lean, on inputs of every kind.
Lean says answer and price; each input then runs with exactly this allowance, with 1 work less and with 1 construction less.
The repository has the patches in and reference/lean/E3-shelf built; Lean is on the path. A wrong price planted in Lean's list must be noticed."""
import collections, importlib.util, json, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R, EV = Path(sys.argv[1]).resolve(), str(Path(sys.argv[2]).resolve()); PROFILE = (sys.argv[3:] + ["a3b-pair"])[0]
s = importlib.util.spec_from_file_location("shelfrun", R / "examples/run.py"); m = importlib.util.module_from_spec(s); sys.dont_write_bytecode = True; s.loader.exec_module(m)
case = lambda c, j, v: {"case": c, "number": j, "payload": v}
odd = [[], [3], [[]], case("option", 0, []), case("option", 1, 7), case("option", 1, []), case("option", 1, case("option", 1, 0)), case("truth", 1, 7), case("order", 1, [])]
numbers = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 255, 256, 2**64, 2**200 - 1]
INPUTS = {"01-add-and-budget": numbers + odd, "02-larger-number": numbers + odd, "03-recursive-sum": [n for n in numbers if n < 300] + [40, 100] + odd,
          "04-tuple-sum": [5, 300] + odd + [[2, 5, 2], [0], [0, 0, 0], [1, [], 2], [[], 1, 2], [1, 2, []], [case("option", 1, 3), 4], [2**70, 1], list(range(20)), [7] * 33],
          "05-first-rule": [0, 9] + odd + [case("option", 1, [1, 2])]}
COUNT = {"option": 2, "order": 3, "truth": 2}
def lean(v):
    if type(v) is int: return f"(.nat {v})"
    if type(v) is dict: return f"(.case ⟨\"{v['case']}\", {COUNT[v['case']]}⟩ {v['number']} {lean(v['payload'])})"
    return "(.tuple [" + ", ".join(map(lean, v)) + "])"
text = """import Shelf.First
open LoomE3
partial def show_ : Value → String
  | .nat n => toString n
  | .tuple vs => "⟨" ++ ",".intercalate (vs.map show_) ++ "⟩"
  | .case c j v => s!"{c.name}.{j}({show_ v})"
def say (v : Value) (p : Pair) : IO Unit := IO.println s!"{show_ v} {p.W} {p.C}"
def main : IO Unit := do
""" + "".join(f"  say (First{n[:2]}.answer {lean(v)}) ({'⟨4, 0⟩' if n[:2] == '05' else f'First{n[:2]}.price {lean(v)}'})\n" for n, vs in INPUTS.items() for v in vs)
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "Say.lean"; f.write_text(text, encoding="utf-8")
    p = subprocess.run(["lake", "env", "lean", "--run", str(f)], cwd=R / "reference/lean/E3-shelf", capture_output=True, text=True)
if p.returncode: sys.exit(p.stdout + p.stderr)
said = [(a, int(w), int(c)) for a, w, c in (l.rsplit(" ", 2) for l in p.stdout.splitlines())]
def run(name, data, W, C):
    t = json.loads((R / f"examples/{name}/program.json").read_text(encoding="utf-8")); t.setdefault("builtin_pool", [])
    doc, b, _ = m.make_start(t, "value", {"data": data, "grant": {"W": W, "C": C}}, *([PROFILE] if PROFILE != "a3b-pair" else []))
    p = subprocess.run([EV, doc["batch"] + "/" + doc["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
    end, paid, _ = m.observe(p.stdout, doc)
    return end, tuple(paid)
def one(job):
    (name, data), (answer, W, C) = job; bad = []; kinds = collections.Counter()
    end, paid = run(name, data, W, C)
    if str(end.get("result")) != answer or paid != (W, C): bad.append(f"{name} {data}: Lean {answer} {W} {C}, evaluator {end} {paid}")
    kinds["none" if answer == "option.0(⟨⟩)" else "number" if answer.isdigit() else "other value"] += 1
    for axis, w, c in [("work", W - 1, C)] + [("construction", W, C - 1)] * (C > 0):
        end, _ = run(name, data, w, c)
        if end.get("stop", {}).get("axis") != axis: bad.append(f"{name} {data} with {w} {c}: {end}")
        kinds["stopped for " + axis] += 1
    return bad, kinds
jobs = list(zip([(n, v) for n, vs in INPUTS.items() for v in vs], said, strict=True))
with ThreadPoolExecutor(4) as pool: out = list(pool.map(one, jobs))
bad = [b for x, _ in out for b in x]; kinds = sum((k for _, k in out), collections.Counter())
(j, (a, W, C)) = jobs[3]; planted = bool(one((j, (a, W + 1, C)))[0])
print("\n".join(bad)); print(f"{PROFILE}: {len(jobs)} inputs, {len(bad)} differ; {dict(kinds)}; a price planted 1 too high is {'noticed' if planted else 'NOT NOTICED'}")
sys.exit(bool(bad) or not planted)
