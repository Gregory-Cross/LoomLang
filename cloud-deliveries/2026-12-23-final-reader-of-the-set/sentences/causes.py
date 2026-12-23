import json,gzip,re
T="/tmp/w/repo/compiler/m2/editions/E3/tests/"
rec={(n,o):t for n,o,t in map(json.loads,gzip.open(T+"records.jsonl.gz","rt"))}
ex={r["name"]:r for r in map(json.loads,open(T+"expected.jsonl"))}
def cause(n):
    out=set()
    for o in("ordinary","linked-exact"):
        t=rec.get((n,o))
        if t:
            l=json.loads(t.split("\n")[0]); out.add(l["report"]["cause"] if "report" in l else "run")
        else: out.add(ex[n]["answers"][o]["words"][:60])
    return out
for r in map(json.loads,open(T+"sentences.jsonl")):
    m=re.match(r"\| (configuration|admission|profile) \| (.*?) \|",r["words"])
    if m: print(m[2],"<-",{n:sorted(cause(n)) for n in r["tests"]})
# coverage of every cause
from collections import defaultdict
c=defaultdict(list)
for n in ex:
    for x in cause(n):
        if " " not in x: c[x].append(n)
print(); [print(k,len(v)) for k,v in sorted(c.items())]
