"""Does every removed guard change the price of some delivered row? (first 600 rows of the new bank for each function kind, all rows if needed)
And: which functions' envelopes fail in the libraries before the guards."""
from oracle import *
from claims_val import val_
from without import guards,take_out
import copy,shapes
D=os.environ["LOOM_DATA"]
def main():
    for f,k in(("integer-F.json","integer"),("fraction-F.json","fraction")):
        doc=load(f); rows=[]
        for l in open(D+"/predictions.jsonl"):
            r=json.loads(l)
            if r["kind"]==k and r["cohort"]!="skew": rows.append((val_(r["cmd"]),(r["W"],r["C"],r["E"])))
        no=[]; n=0
        for dn,s,arm,name in guards(doc):
            if dn in("q_red","q_solvevalid") or(k=="fraction" and dn in("div","check")): continue
            m=Machine(take_out(doc,dn,s,arm),cap=300000); n+=1
            for v,p in rows:
                try: a=m.run(v)[1:]
                except Exception: a=None
                if a!=p: break
            else: no.append(name)
        print(k,"guards taken out",n,"with no change of price:",no)
    old={"integer-F.json":Machine(load("integer-O.json")),"fraction-F.json":Machine(load("fraction-O.json"))}; bad=set()
    for d,op,kind,xs,c,e in shapes.cases():
        if kind=="envelope" and old[d].run(c)[0]!=e: bad.add(op)
    print("envelopes that fail before the guards:",sorted(bad))
big(main)
