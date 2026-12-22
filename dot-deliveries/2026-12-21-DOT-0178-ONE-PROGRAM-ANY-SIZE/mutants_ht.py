"""Three concrete rank-invariant faults on the H4 paper fixture."""
from copy import deepcopy
from pathlib import Path
import json
from build_ht import defns,document,seq,V,B,C,Let,nil
from measure_ht import Capture
from rank_alternatives import replace_def

def drop_main(d):
    # Keep the real enumeration intact but present its tail to the matrix.
    # Diagnose at the earliest transmitted pairing inventory at the handoff
    # (not at the internal correct list before this loss).
    olds=d["program"]["definitions"]
    mode=defns("clock")
    params,body=mode["main"]
    def replace(node):
        if node[0]=="let":
            tag,name,value,cont=node
            if name=="pairs":
                return Let(name,seq(value,nil(),"pbad",B(V("pbad"))),cont)
            return Let(name,value,replace(cont))
        if node[0]=="case_of":
            return (node[0],node[1],node[2],tuple((k,n,replace(x)) for k,n,x in node[3]),replace(node[4]))
        return node
    replace_def(d,"main","t",replace(body))
    d["selection"]=["main",next(s for s,r in olds["main"]["sites"].items() if r[:2]==["call","eliminate"]),1]
    return d

def reverse_rows(d):
    # Change only the row convention; no corresponding reversal of the
    # labels or columns. As an unlabelled matrix this is a row permutation.
    mode=defns("clock")
    # The altered start puts one extra restore operation between the row
    # walk and elimination, preserving value rank but violating axis order.
    params,body=mode["main"]
    def replace(node):
        if node[0]=="let":
            tag,name,value,cont=node
            if name=="table":
                return Let(name,C("restore",value,nil()),cont)
            return Let(name,value,replace(cont))
        if node[0]=="case_of":
            return (node[0],node[1],node[2],tuple((k,n,replace(x)) for k,n,x in node[3]),replace(node[4]))
        return node
    replace_def(d,"main","t",replace(body))
    d["selection"]=["main",next(s for s,r in d["program"]["definitions"]["main"]["sites"].items()
                                 if r[:2]==["call","eliminate"]),1]
    return d

class Transmitted(Capture):
    def invoke(self,d,args,act,frames):
        if frames==2 and d=="eliminate":
            self.received=args[0]
        return super().invoke(d,args,act,frames)

class FirstEmptyDiscount(Capture):
    """Single bad tariff arm: wrongly make the first held empty content free in C."""
    def __init__(self,d):
        super().__init__(d)
        self.changed=False
    def pay(self,tag,d,n,act,frames,w,c,build=None,**kw):
        if tag=="tuple" and w==c==1 and not self.changed:
            assert () in self.intern
            self.changed=True
            c=0
        return super().pay(tag,d,n,act,frames,w,c,build,**kw)

def main():
    from measure_ht import table
    from verify_ht import rank_by_explicit_span
    ref=json.loads(Path("programs/H4.json").read_text())
    gold=Transmitted(ref)
    g=gold.run()
    base=table(gold.received)
    changes=[]
    for kind,make in (("drop-pair",drop_main),("reverse-row-slots",reverse_rows)):
        eng=Transmitted(make(document(4,"clock")))
        run=eng.run()
        got=table(eng.received)
        assert g["answer"]==run["answer"]==rank_by_explicit_span(got)[0]==2
        observable=({"expected_transmitted_pairings":len(base),"mutated_transmitted_pairings":len(got)}
                    if kind=="drop-pair" else
                    {"coordinate":[0,0],"expected_entry":base[0][0],"actual_entry":got[0][0]})
        assert len(set(v for k,v in observable.items() if k!="coordinate"))==2
        changes.append({"name":kind,"rank":run["answer"],"observable":observable,"rows_seen_by_rank":got})
    ref=deepcopy(ref)
    n=next(s for s,r in ref["program"]["definitions"]["main"]["sites"].items() if r==["tuple",[]])
    ref["selection"]=["main",n,1]
    normal=Capture(ref).run()
    bug=FirstEmptyDiscount(ref)
    bad=bug.run()
    assert bug.changed and normal["answer"]==bad["answer"]==2
    assert normal["available"]=={"W":0,"C":0} and bad["available"]=={"W":0,"C":1}
    assert normal["linked_exact_sample"]["selected_debit"]==[1,1]
    assert bad["linked_exact_sample"]["selected_debit"]==[1,0]
    changes.append({"name":"erase-constructed-cell-on-held-empty","rank":bad["answer"],"site":ref["selection"],
                    "normal_sample":normal["linked_exact_sample"],"bad_sample":bad["linked_exact_sample"],
                    "normal_final_available":normal["available"],"bad_final_available":bad["available"]})
    Path("MUTANTS.json").write_text(json.dumps(changes,indent=2)+"\n")
    print(json.dumps(changes,sort_keys=True))
if __name__=="__main__": main()
