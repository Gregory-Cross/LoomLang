# a row with only the member written
python3 - $E/tests/sentences.jsonl <<X
import sys,json; p=sys.argv[1]; r=[json.loads(l) for l in open(p,encoding="utf-8")]
i=next(i for i,x in enumerate(r) if x["words"].startswith("| add.natural")); r[i]={"section":r[i]["section"],"words":r[i]["words"],"written":["the-export-is-b"]}
open(p,"w",encoding="utf-8").write("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in r))
X
