"""compiled.py REPOSITORY: runs the compiled programs of a tree over the set and writes set/compiled.json anew; prints every difference from the list of the second review."""
import json, subprocess, sys, tempfile, concurrent.futures as cf
from pathlib import Path
W = Path(__file__).resolve().parent; SET = W.parent / "set"; sys.path.insert(0, str(SET)); sys.dont_write_bytecode = True
import run
repo = Path(sys.argv[1]).resolve()
old = json.loads(subprocess.run(["git", "-C", str(repo), "show", "35ac6dc:cloud-deliveries/2026-12-23-whole-test-set/set/compiled.json"], capture_output=True, check=True).stdout)
rows = [json.loads(x) for x in (SET / "expected.jsonl").read_text(encoding="utf-8").split("\n") if x]
records = {(n, o): t.encode() for n, o, t in map(json.loads, run.gzip.decompress((SET / "records.jsonl.gz").read_bytes()).decode().split("\n")[:-1])}
REASON = "the compiler has no definitions by rules yet that may end without a match"
new, bad = dict(not_run={}, words={}), 0
with tempfile.TemporaryDirectory() as folder:
    ask = run.Compiled(repo, folder).answers
    with cf.ThreadPoolExecutor(4) as pool:
        got = list(pool.map(lambda r: ask(r["name"], (SET / "documents" / (r["name"] + ".json")).read_bytes()[:-1]), rows))
for r, g in zip(rows, got):
    n = r["name"]
    if g == "rules": new["not_run"][n] = dict(kind="rules", reason=REASON); continue
    if isinstance(g, tuple):
        new["not_run"][n] = old["not_run"][n]
        for o, a in g[1].items(): assert run.before_the_stop(r["answers"][o], records[n, o], a, old["not_run"][n]["lines"]) is None
        continue
    words = {}
    for o, a in g.items():
        e = r["answers"][o]
        wrong = run.judge(e, records.get((n, o)), a, a[2] if a[0] == 2 else None)
        if wrong or a[0] == 2 and run.grounds(a[2]) != run.grounds(run.due_words(e)): bad += 1; print("WRONG", n, o, wrong)
        words[o] = a[2] if a[0] == 2 else None
    if any(words[o] not in (None, run.due_words(r["answers"][o])) for o in words): new["words"][n] = words
for t in ("not_run", "words"):
    for n in sorted(old[t].keys() | new[t].keys()):
        if n not in new[t]: print("%s: gone  %s" % (t, n), "" if t == "not_run" else old[t][n])
        elif n not in old[t]: print("%s: added %s" % (t, n), new[t][n])
        elif t == "words" and old[t][n] != new[t][n]: print("words: changed", n, "\n   ", old[t][n], "\n   ", new[t][n])
print(len(new["not_run"]), "not run,", len(new["words"]), "refused in their own words,", bad, "wrong")
if not bad: (SET / "compiled.json").write_bytes((json.dumps(new, indent=1, ensure_ascii=False) + "\n").encode())
