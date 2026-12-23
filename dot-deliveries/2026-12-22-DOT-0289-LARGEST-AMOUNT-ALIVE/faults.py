"""Six tiny abstract owner-ledger controls; not installed runtime mutations."""
import copy,json
from pathlib import Path
from checker import check
P=Path(__file__).resolve().parent
ds=[json.loads(x) for x in (P/"DOCUMENTS.jsonl").read_text().splitlines()]
recs=[json.loads((P/("RECORD-%02d.json"%i)).read_bytes()) for i in range(1,11)]
# each starts with a correct ledger; operations change one isolated field/action
cases=[]
def make(name,i,mut):
    r=copy.deepcopy(recs[i]);mut(r["rows"]);cases.append((name,i,r))
def target(rows,kind):return next(x for x in rows if x["kind"]==kind)
def dupdrop(rows):
    a=target(rows,"drop.operands")["actions"];a.append(a[0].copy())
def dangling(rows):
    a=next(x for x in rows if x["kind"]=="commit" and x["row"]=="local.read")["actions"];a[0][2]="absent"
def earlyclose(rows):
    target(rows,"return")["actions"].insert(0,["close","f0"])
def mispay(rows):
    next(x for x in rows if x["kind"]=="commit" and x["pair"][1]>0)["pair"][1]+=1
def omitcleanup(rows):
    target(rows,"cleanup")["actions"].pop(0)
def lostarg(rows):
    target(rows,"failure.transfer")["actions"].pop(0)
for name,i,f in [
    ("double release",0,dupdrop),("retain unknown",0,dangling),
    ("frame closed before binders",0,earlyclose),("C debit inconsistent with formation",0,mispay),
    ("lost terminal owner release",0,omitcleanup),("lost unmatched argument",6,lostarg)]:
    make(name,i,f)
out=[]
for name,i,r in cases:
    assert check(ds[i],recs[i])
    try:check(ds[i],r)
    except ValueError as ex:out.append({"fault":name,"healthy":ds[i]["name"],"refused":str(ex)})
    else:raise AssertionError(name)
(P/"FAULTS.json").write_text(json.dumps(out,indent=2)+"\n");print("six isolated toy checker faults refused")
