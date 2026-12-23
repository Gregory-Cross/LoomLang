"""python3 -B sample.py SET : the 28 + 12 sentences by the rule fixed in the card."""
import json,hashlib,sys
rows=[json.loads(l) for l in open(sys.argv[1]+"/sentences.jsonl",encoding="utf-8")]
rows.sort(key=lambda r:hashlib.sha256(("review|"+r["section"]+"|"+r["words"]).encode()).hexdigest())
a=[r for r in rows if r.get("tests")][:28]; b=[r for r in rows if not r.get("tests")][:12]
for r in a+b: print(json.dumps(r,ensure_ascii=False))
