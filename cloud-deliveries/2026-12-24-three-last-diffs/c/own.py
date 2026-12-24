"""Numbers of OWNER.md out of the evaluator itself: pair of itself 18 times; the length of its answer both ways; 'yes'."""
import json, ocaml
from write import program
def run(p,x,**k):
    return ocaml.run(program(p,x,L=10**7,**k))
e="x"
body=("t","v17","v17")
for i in range(17,0,-1): body=("let","v%d"%i,("t","v%d"%(i-1) if i>1 else "x","v%d"%(i-1) if i>1 else "x"),body)
r=run({"main":(("x",),body)},7); b=r["end"]
print("largest",r["largest_alive"],"list",len(json.dumps(b["blocks"],separators=(",",":"))))
def text(i):
    k=b["blocks"][i]
    return str(k[1]) if k[0]=="natural" else "["+",".join(map(text,k[1]))+"]"
print("in full",len(text(b["result"])))
