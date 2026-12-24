"""What compiled programs say of the new documents, for a4_set.json.   python3 compiled.py TREE REPORT.json ... > compiled.json
The reports are those of a4_set.py on a tree to which add.py has added the documents. Nothing DIFFERENT may stand there."""
import json, sys
known = json.load(open(sys.argv[1] + "/compiler/m2/development/a4_set.json", encoding="utf-8")); now = {}
for f in sys.argv[2:]: now.update(json.load(open(f, encoding="utf-8")))
bad = [n for n, v in now.items() if "DIFFERENT" in str(v)] + [n for n, v in known.items() if n in now and now[n] != v]
if bad: sys.exit(f"different: {bad}")
keys = {l.split("\t")[0] for l in open(sys.argv[1] + "/compiler/m2/editions/E4/tests/KEYS.tsv", encoding="utf-8") if " M." in l or "\tM." in l}
print(json.dumps({n: v for n, v in sorted(now.items()) if n in keys}, ensure_ascii=False, indent=0))
