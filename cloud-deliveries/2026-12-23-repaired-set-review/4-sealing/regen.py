"""python3 -B regen.py SET decided=REF today=REF   writes expected.jsonl and the records anew from evaluators, for the documents in SET/documents.
Rows that exist keep their place and `source`; new documents go to the end. This is the step that the README doesn't name a tool for."""
import gzip, importlib.util, json, sys, collections
from pathlib import Path
S = Path(sys.argv[1]).resolve(); refs = dict(a.split("=") for a in sys.argv[2:])
spec = importlib.util.spec_from_file_location("r", S/"run.py"); r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
rows = [json.loads(l) for l in open(S/"expected.jsonl", encoding="utf-8")]
have = {x["name"]: x for x in rows}; files = {p.stem for p in (S/"documents").iterdir()}
rows = [x for x in rows if x["name"] in files] + [dict(name=n, source="trial", document="", decided={}, today={}) for n in sorted(files - set(have))]
n = collections.Counter()
for rule in ("decided", "today"):
    if rule not in rows[0]: continue
    old = {(a, b): t for a, b, t in map(json.loads, gzip.decompress((S/("records-%s.jsonl.gz" % rule)).read_bytes()).decode().split("\n")[:-1])}
    recs = []
    for x in rows:
        raw = (S/"documents"/(x["name"]+".json")).read_bytes(); x["document"] = r.sha(raw)
        for o in r.OBSERVERS:
            if rule in refs:
                code, out, words = r.ask_evaluator(refs[rule], raw[:-1] if raw.endswith(b"\n") else raw, o)
            else: code, out, words = x[rule][o]["exit"], old.get((x["name"], o), "").encode(), x[rule][o].get("words", "")
            new = dict(ending=r.ending(code, out, words), exit=code, **(dict(sha256=r.sha(out)) if code == 0 else dict(words=words)))
            n[rule + (" same" if x[rule].get(o) == new else " changed or new")] += 1
            x[rule][o] = new
            if code == 0: recs.append([x["name"], o, out.decode()])
    (S/("records-%s.jsonl.gz" % rule)).write_bytes(gzip.compress("".join(json.dumps(t, ensure_ascii=False)+"\n" for t in recs).encode(), 9, mtime=0))
(S/"expected.jsonl").write_bytes("".join(json.dumps(x, ensure_ascii=False)+"\n" for x in rows).encode())
print(dict(n))
