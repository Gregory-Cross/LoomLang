import json
from pathlib import Path
S=Path('..')
L=[]
for n,f in (("author","authors/cloud-deliveries/2026-12-23-one-test-set/work/faults.jsonl"),("patch","rev/cloud-deliveries/2026-12-23-review-of-the-test-set/patch/missed-faults.jsonl"),("review-40","rev/cloud-deliveries/2026-12-23-review-of-the-test-set/4-faults/faults.jsonl")):
    for l in open(S/f):
        x=json.loads(l); ed=x.get("edits") or [[x["file"],x["old"],x["new"]]]
        ed=[[e[0],*[y for y in e[1:] if isinstance(y,str)]] for e in ed]
        L.append((n,x["id"],x["side"],x.get("title") or x.get("expect"),ed))
src={}
def text(name):
    b=Path(name).name
    if b not in src:
        c=[S/'ref-decided-src'/b]+list((S/'repo-decided/compiler/m2').rglob(b)); c=[p for p in c if p.exists()]; src[b]=c[0].read_bytes().decode() if c else ""
    return src[b]
def span(f,o):
    t=text(f); i=t.find(o) if isinstance(o,str) else -1; return (Path(f).name,i,i+len(o)) if i>=0 and o else None
if __name__=="__main__":
  import sys
  un=sum(1 for n,i,s,t,ed in L for e in ed if len(e)<3 or not span(e[0],e[1])); print("edits not located",un,"of",sum(len(x[4]) for x in L))
  for x in map(json.loads,open('faults.jsonl')):
    a=span(x["file"],x["old"]); print("##",x["id"],x["breaks"])
    for n,i,s,t,ed in L:
        for e in ed:
            b=span(e[0],e[1]) if len(e)>2 else None
            if b and a[0]==b[0] and b[1]-60<a[2] and a[1]<b[2]+60 and b[2]-b[1]<1500: print("   ",n,i,t[:150],"||",str(e[2])[:110].replace("\n"," ")); break
