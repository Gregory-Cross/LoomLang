"""Second calculation: direct integer squaring and closed accounting census.
Does not import desk or traverse the program.
"""
import json
from pathlib import Path
from collections import defaultdict

def width(n):
    k=1
    while n>=2**k:k+=1
    return k
def fee(op,x,y):
    a,b=width(x),width(y); m=max(a,b); p=width(2*(a+b+2))
    if op=="cmp": return a+b+3+4*p+1+(2*m if a==b else 0),2
    if op=="add": return a+b+3*(m+1)+4*p,width(x+y)
    assert x>=y
    return a+b+a+4*p+2*(m+1),width(x-y)

# Direct squaring over the entire residue ring (independent of recurrence),
# and then construct the exact invoices for the proved control path.
residues=[k*k%127 for k in range(127)]
assert 126 not in residues
assert len(set(residues))==64
ledger=defaultdict(lambda:[0,0,0])
def add(row,w,c,n=1):
    z=ledger[row]; z[0]+=n; z[1]+=w*n; z[2]+=c*n
def arithmetic(op,x,y):
    row={"cmp":"compare.same-width" if width(x)==width(y) else "compare.different-width",
         "add":"add.natural","sub":"sub.natural"}[op]
    add(row,*fee(op,x,y))
# Entry, then two locals and one literal, then call.
add("top.entry",1,0);add("local.read",1,0,2);add("literal.read",1,0);add("call.ordinary",1,0)
wrapped=[]
for i in range(64):
    s=residues[i]; d=2*i+1
    add("local.read",1,0,2);add("literal.read",1,0,2)
    arithmetic("cmp",s,126);arithmetic("cmp",i,63)
    assert s<126
    if i==63:
        add("literal.read",1,0);break
    t=s+d
    assert t<254
    # initializer (two locals), then mod compare (local, literal)
    add("local.read",1,0,3);add("literal.read",1,0)
    arithmetic("add",s,d);arithmetic("cmp",t,127)
    # both increment arguments: (local, literal) x 2,
    # residue arg: local or (local,literal,sub).
    add("local.read",1,0,3);add("literal.read",1,0,2)
    arithmetic("add",i,1)
    if t>=127:
        wrapped.append(i)
        add("literal.read",1,0); arithmetic("sub",t,127)
    arithmetic("add",d,2); add("call.ordinary",1,0)
    assert (t-127 if t>=127 else t)==residues[i+1]

r={"direct_residues_0_to_126":residues,"distinct_residues":len(set(residues)),
   "target_126_count":residues.count(126),"wrap_indices_0_to_62":wrapped,
   "counts":{k:v[0] for k,v in sorted(ledger.items())},
   "row_debits":{k:v[1:] for k,v in sorted(ledger.items())},
   "total_events":sum(v[0] for v in ledger.values()),
   "debit":[sum(v[1] for v in ledger.values()),sum(v[2] for v in ledger.values())]}
# Compare only after complete independent calculations.
actual=json.loads(Path("DESK.json").read_bytes())
assert r["counts"]==actual["stats"]["counts"]
assert r["row_debits"]==actual["stats"]["row_debits"]
assert r["total_events"]==actual["stats"]["commits"]
assert r["debit"]==actual["stats"]["debit"]
actual_activations=[json.loads(line)["arguments"] for line in Path("ACTIVATIONS.jsonl").read_text().splitlines()]
assert actual_activations==[[0]]+[[i,residues[i],2*i+1] for i in range(64)]
Path("INDEPENDENT.json").write_text(json.dumps(r,indent=2)+"\n")
print(json.dumps({"independent_total":r["total_events"],"debit":r["debit"],
                  "distinct":r["distinct_residues"],"count126":r["target_126_count"],
                  "wrap_count":len(wrapped),"all_rows_agree":True},indent=2))
