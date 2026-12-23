"""The records that a writer made from the pages and E3-h alone, against the evaluator. usage: compare_blind.py EVALUATOR DOCUMENTS OUT_FOLDER"""
import json, pathlib, subprocess, sys
from collections import Counter, defaultdict
exe, docs, out = sys.argv[1], pathlib.Path(sys.argv[2]).read_text(encoding="utf-8").splitlines(), pathlib.Path(sys.argv[3])
MISSING = "(absent)"; found, where, lines, same, total = Counter(), defaultdict(set), Counter(), 0, 0; sample = {}
def walk(a, b, p, hit):
    if type(a) is dict and type(b) is dict:
        for k in sorted(set(a) | set(b)): walk(a.get(k, MISSING), b.get(k, MISSING), p + "." + k, hit)
    elif type(a) is list and type(b) is list and len(a) == len(b):
        for x, y in zip(a, b): walk(x, y, p + "[]", hit)
    elif type(a) is not type(b) or a != b: hit(p, a, b)
for i, text in enumerate(docs):
    d = json.loads(text)
    for o in ("ordinary", "linked-exact"):
        raw = text.encode(); r = subprocess.run([exe, d["batch"] + "/" + d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True)
        blind = (out / f"{i}-{o}.jsonl").read_bytes(); total += 1; same += blind == r.stdout
        A, B = blind.splitlines(), r.stdout.splitlines(); lines["evaluator"] += len(B); lines["equal"] += sum(x == y for x, y in zip(A, B))
        print(i, d["start"], o, "exit", r.returncode, "SAME" if blind == r.stdout else "DIFFER", "lines", len(A), len(B), "equal lines", sum(x == y for x, y in zip(A, B)))
        for x, y in zip(A, B):
            x, y = json.loads(x), json.loads(y)
            def hit(p, a, b): found[y["kind"] + p] += 1; where[y["kind"] + p].add(i); sample.setdefault(y["kind"] + p, (y.get("site"), a, b))
            walk(x, y, "", hit)
print("streams equal", same, "of", total, dict(lines))
for p, n in found.most_common(): print(n, p, "documents", sorted(where[p]), "| site, blind, evaluator:", json.dumps(sample[p], ensure_ascii=False)[:260])
