"""Measure alternative bodies for the row-XOR part of the 0178 H_t fixture."""
from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter
import json
from build_ht import document,seq,if_bit,H,B,cons,nil,C,Let,V,Pack
from measure_ht import measure

ALTS=("direct-cons","two-at-a-time")

def replace_def(d,name,params,body):
    # Make exactly one replacement in a standalone experimental document.
    p=Pack()
    for i in range(9): p.pool_ref(i)
    expect=d["pool"].copy()
    d["program"]["definitions"][name]=p.definition(name,tuple(params.split()),body)
    assert d["pool"]==expect==p.pool
    return d

def xor(l,r):
    return if_bit(H(V(l)),H(V(r)),if_bit(H(V(r)),V("one"),V("zero")))

def alt(t,kind):
    d=document(t,"clock")
    if kind=="direct-cons":
        # Recursive return is used as the tail of a constructor, so the
        # language may not reuse the pending frame at that call.
        body=seq(V("a"),nil(),"ap",
                 seq(V("b"),nil(),"bp",
                     cons(xor("ap","bp"),C("xorrows",B(V("ap")),B(V("bp")),V("out"),V("zero"),V("one")))))
    elif kind=="two-at-a-time":
        # Two cells wait in one activation, not one. Avoid the final reverse
        # while requiring at most ceil(row_cells/2) non-tail recursions.
        rec=C("xorrows",B(V("a2")),B(V("b2")),V("out"),V("zero"),V("one"))
        two=cons(V("first"),cons(xor("a2","b2"),rec))
        both=seq(B(V("ap")),cons(V("first"),nil()),"a2",seq(B(V("bp")),nil(),"b2",two))
        body=seq(V("a"),nil(),"ap",seq(V("b"),nil(),"bp",Let("first",xor("ap","bp"),both)))
    else:
        raise ValueError(kind)
    return replace_def(d,"xorrows","a b out zero one",body)

def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument("panel",type=Path,help="verified primary panel")
    p.add_argument("--t",type=int,choices=(4,6,8),nargs="+",default=(4,6,8))
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    normal={r["t"]:r for r in json.loads(a.panel.read_text())["runs"] if r["arm"]=="clock"}
    rows=[]
    for t in a.t:
        for kind in ALTS:
            start=perf_counter()
            r=measure(alt(t,kind),"clock",t,fast=t==8)
            if r["status"]=="returned":
                for k in ("answer","compatibility_table","matrix_order_mates"):
                    assert r[k]==normal[t][k],(t,kind,k)
            for k in ("compatibility_table","matrix_order_mates"):
                r.pop(k,None)
            r.update(rank_scheme=kind,seconds=round(perf_counter()-start,3))
            rows.append(r)
            print(kind,t,r["status"],r["answer"],r["paid_steps"],r["debit"],r["greatest_open_frames"],
                  r["stages"]["rank"],r["seconds"],flush=True)
    a.out.write_text(json.dumps(rows,indent=2)+"\n")
if __name__=="__main__": main()
