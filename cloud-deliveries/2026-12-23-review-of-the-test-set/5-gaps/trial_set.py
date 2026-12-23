"""trial_set.py SET DECIDED_REF TODAY_REF DOCUMENTS OUT: a copy of the set with DOCUMENTS added, answers taken from the two evaluators, sealed again.
For trials only: the answers of new documents are the evaluator's until a person has checked them against the page."""
import gzip, hashlib, json, shutil, subprocess, sys
from pathlib import Path
S, D, T, N, O = [Path(x).resolve() for x in sys.argv[1:6]]
shutil.rmtree(O, ignore_errors=True); shutil.copytree(S, O)
sys.path.insert(0, str(O)); sys.dont_write_bytecode = True
import run
rows = [json.loads(x) for x in (O / "expected.jsonl").read_text(encoding="utf-8").splitlines() if x]
packs = {k: [json.loads(x) for x in gzip.decompress((O / ("records-%s.jsonl.gz" % k)).read_bytes()).decode().split("\n") if x] for k in run.RULES}
rules = []
for p in sorted(N.glob("*.json")):
    raw = p.read_bytes(); assert raw.endswith(b"\n") and raw.count(b"\n") == 1 and not (O / "documents" / p.name).exists()
    shutil.copy(p, O / "documents"); r = dict(name=p.stem, document=run.sha(raw))
    if b'"rules"' in raw: rules.append(p.stem)
    for rule, ref in (("decided", D), ("today", T)):
        r[rule] = {}
        for o in run.OBSERVERS:
            code, out, words = run.ask_evaluator(str(ref), raw[:-1], o)
            e = dict(ending=run.ending(code, out, words), exit=code)
            if code == 0: e["sha256"] = run.sha(out); packs[rule].append([p.stem, o, out.decode()])
            else: e["words"] = words
            r[rule][o] = e
    rows.append(r)
j = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
(O / "expected.jsonl").write_text("".join(j(r) + "\n" for r in rows), encoding="utf-8")
for k, v in packs.items(): (O / ("records-%s.jsonl.gz" % k)).write_bytes(gzip.compress("".join(j(x) + "\n" for x in v).encode(), mtime=0))
c = json.loads((O / "compiled.json").read_text(encoding="utf-8"))
for n in rules:
    if next(r for r in rows if r["name"] == n)["decided"]["ordinary"]["exit"] == 0 and "report" != next(r for r in rows if r["name"] == n)["decided"]["ordinary"]["ending"]:
        c["not_run"][n] = dict(kind="rules", reason="the compiler has no definitions by rules yet")
(O / "compiled.json").write_text(json.dumps(c, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
p = subprocess.run([sys.executable, "-B", "seal.py", "a trial with the documents of part 5-gaps"], cwd=O, capture_output=True, text=True); print(p.stdout[-300:], p.stderr[-500:])
