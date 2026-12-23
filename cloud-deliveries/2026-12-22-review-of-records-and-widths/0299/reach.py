"""Forms that a set of starts reaches, from the evaluator's own records.

usage: python3 -B reach.py TOOLS EVALUATOR OUT.json FILE...     FILE: a start, a list of starts, or PROGRAMS.jsonl of generate.py
       python3 -B reach.py --table NAME=OUT.json ...            a line per form that not every set reaches"""
import collections, json, sys
def table(args):
    sets = [(a.split("=")[0], json.load(open(a.split("=")[1]))["forms"]) for a in args]; g = collections.defaultdict(list)
    for k in sorted(set().union(*[s for _, s in sets])): g[k.split(":")[0] if ":" in k else k.split("@")[0] + "@row"].append([k.split(":", 1)[1] if ":" in k else k.split("@")[1].strip(":")] + [s.get(k, 0) for _, s in sets])
    print("group | form:" + "/".join(n for n, _ in sets))
    for a, b in g.items(): print(a, "|", " ".join("%s:%s" % (x[0], "/".join(map(str, x[1:]))) for x in b))
if sys.argv[1] == "--table": table(sys.argv[2:]); sys.exit()
sys.path.insert(0, sys.argv[1]); from run_start import run
import forms
docs = []
for f in sys.argv[4:]:
    if f.endswith(".jsonl"): docs += [json.loads(json.loads(l)["text"]) for l in open(f, encoding="utf-8")]
    else: x = json.load(open(f, encoding="utf-8")); docs += x if isinstance(x, list) else [x]
c = collections.Counter()
for d in docs:
    code, rec, err, _ = run(sys.argv[2], d); f = forms.features(d, rec, code); c.update(f)
    if code: print(d["start"], code, err.strip()[:150])
json.dump({"programs": len(docs), "forms": dict(sorted(c.items()))}, open(sys.argv[3], "w")); print(len(docs), "starts", len(c), "forms")
