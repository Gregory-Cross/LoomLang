"""Runs the new documents on the unchanged programs and on planted ones (folders that plant40.py left).
  python3 -B check_new.py SETFOLDER DOCUMENTS EVALUATOR COMPILER_TREE PLANTS RESULTS [FAULTID=DOCUMENT ...]
The right record is the unchanged evaluator's. A compiled refusal has words of its own, so there only the exit is compared; two
evaluators must also refuse in the same words."""
import json, subprocess, sys, tempfile
from pathlib import Path
suite, documents, evaluator, tree, plants, results, *pairs = sys.argv[1:]
code = """
import sys, json, tempfile
from pathlib import Path
suite, kind, program, documents, *names = sys.argv[1:]
sys.path.insert(0, suite)
import run
out = {}
with tempfile.TemporaryDirectory() as folder:
    side = run.Compiled(program, folder) if kind == "compiled" else None
    for n in names:
        raw = Path(documents, n + ".json").read_bytes()[:-1]
        got = side.answers(n, raw) if side else {o: run.ask_evaluator(program, raw, o) for o in run.OBSERVERS}
        out[n] = got if isinstance(got, str) else {o: [a[0], a[1].decode("utf-8", "replace"), a[2]] for o, a in (got[1] if isinstance(got, tuple) else got).items()}
print(json.dumps(out))
"""
def ask(kind, program, names):
    p = subprocess.run([sys.executable, "-B", "-c", code, suite, kind, str(program), documents, *names], capture_output=True, text=True, timeout=600)
    if p.returncode: raise SystemExit(p.stderr[-1500:])
    return json.loads(p.stdout)
def differs(want, got, words=False):
    if isinstance(got, str): return None if got == "rules" else got
    sys.path.insert(0, suite); import run
    for o in run.OBSERVERS:
        a, b = want[o], got[o]
        if a[0] != b[0]: return "%s: exit %s, not %s: %s" % (o, b[0], a[0], b[2][:160])
        if words and a[2] != b[2]: return "%s: refused in other words: %s" % (o, b[2][:160])
        if a[1] != b[1]: return "%s: %s" % (o, run.place(a[1].encode(), b[1].encode()))
    return None
names = sorted(p.stem for p in Path(documents).glob("*.json"))
right = ask("evaluator", evaluator, names)
rows = []
for n, got in ask("compiled", tree, names).items():
    rows.append(dict(program="unchanged compiled", document=n, evaluator_exit=right[n]["ordinary"][0], compiled="NOT RUN (rules)" if got == "rules" else "differs: %s" % differs(right[n], got) if differs(right[n], got) else "same"))
for pair in pairs:
    i, n = pair.split("=")
    folder = Path(plants, i)
    kind, program = ("evaluator", folder / "ref") if (folder / "ref").exists() else ("compiled", folder)
    d = differs(right[n], ask(kind, program, [n])[n], kind == "evaluator")
    rows.append(dict(fault=i, document=n, fails=d is not None, how=d))
Path(results).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
for r in rows: print(json.dumps(r, ensure_ascii=False)[:420])
