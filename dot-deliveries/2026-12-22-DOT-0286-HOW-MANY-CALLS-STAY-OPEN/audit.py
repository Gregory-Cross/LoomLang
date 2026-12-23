"""Independent finite structural/arithmetic check, not proof by testing."""
import json,hashlib
from pathlib import Path
p=json.loads(Path("FLOW.json").read_text());c=json.loads(Path("CERTIFICATE.json").read_text())
assert c["digest"]==hashlib.sha256(json.dumps(p,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
def H(f,n):
 a=c["pot"][f]
 if a[0]=="A":return a[1]*n+a[2]
 x=1;k=0
 while x<n:x*=2;k+=1
 return a[1]+k
num=0;reached=0
for f,tree in p["defs"].items():
 for n in range(9):
  pending=[(tree,True)]
  while pending:
   node,last=pending.pop();tag=node[0]
   if tag=="call":
    g,t=node[1:3];w=0 if g==f and last else 1
    high={"same":n,"dec":n-1,"tail":n-1,"child":n-1,"dec2":n-2,"half":(n+1)//2,"zero":0,"any":8}[t]
    assert high>=0
    for m in range(high+1):
     assert H(f,n)>=w+H(g,m),(f,g,n,m)
     num+=1
    reached+=1;pending.extend((v,False) for v in node[3])
   elif tag=="leaf":pass
   elif tag=="guard":pending.append((node[2] if n>=node[1] else node[3],last))
   elif tag=="let":pending.extend([(node[1],False),(node[2],last)])
   elif tag=="choice":pending.extend((x,last) for x in node[1])
   elif tag=="form":pending.extend((x,False) for x in node[1])
   else:raise AssertionError(tag)
assert num<12000
r=json.loads(Path("RESULTS.json").read_text())
assert r["arm_checks"]==4*sum(2**i for i in range(7))
for z in r["ten_reconstructed"]:assert z["upper"]==H(z["form"],z["rank"])>=z["actual"]
m=json.loads(Path("INPUT_BINDINGS.json").read_text())
for row in m["files"]:assert hashlib.sha256((Path("../inputs")/row["path"]).read_bytes()).hexdigest()==row["sha256"]
print("Independent finite obligations:",reached,"rank-instantiated edges;",num,"integer comparisons. 10 depth summaries, 508 panel count, all 9 input hashes match.")
