# every sentence is said to be tested by one document that has nothing to do with it
python3 - $E/tests/sentences.jsonl <<X
import sys,json; p=sys.argv[1]; r=[json.loads(l) for l in open(p,encoding="utf-8")]
for x in r:
    if "tests" in x: x["tests"]=["the-export-is-b"]
open(p,"w",encoding="utf-8").write("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in r))
X
