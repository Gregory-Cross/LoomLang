"""Direct diagnostic programs for three targeted group-fault families."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from fixture import V,L,T,A,C,Let,seq,cons,nil,if_bit,H,B,replace,xor_group,encode,ddoc
from paper_template import zbit,obit
import paper_meter as M

CAP={"W":1_000_000,"C":100_000}
PROBE_CASES=(
    ("correct",11),
    ("drop-final-group",5),
    ("repeat-final-group",23),
    ("wrong-truth",15),
)

def bits_expr(seq_bits):
    out=nil()
    for bit in reversed(seq_bits):
        out=cons(V("one" if bit else "zero"),out)
    return out

def dd_probe(kind,grant=None,k=2,rows=None,style="compact-trim"):
    assert k in (2,4,8,16,32)
    healthy_a=(1,)+(0,)*(k-1)+(1,)
    healthy_b=(1,)+(1,)+(0,)*(k-2)+(0,)
    if rows is not None:
        healthy_a,healthy_b=rows
    template=ddoc(8,k,style)
    template["program"]["definitions"]={}
    template["start"]="row-group-"+kind+f"-k{k}"
    template["context"]["program"]=template["start"]
    template["grant"]=CAP.copy() if grant is None else grant.copy()
    args=(V("a"),V("b"),V("zero"),V("one"))
    params,body=xor_group(k,style,kind)
    assert params=="a b zero one"
    r={"xorrows":(params,body)}
    if kind in ("drop-final-group","repeat-final-group"):
        # Look ahead at most k+1 cells to identify only the final group.
        # The modifier does not touch any preceding full group. The final
        # operation now either skips it or appends a second copy.
        def check(q,slots,yes,no,i=0):
            v=f"look{i}"
            return seq(q,yes,v,
                       no if slots==0 else check(B(V(v)),slots-1,yes,no,i+1))
        yes=nil()
        if kind=="repeat-final-group":
            r["copytail"]=("r tail",seq(V("r"),V("tail"),"p",
                            cons(H(V("p")),C("copytail",B(V("p")),V("tail")))))
            r["unmodified"]=params,body
            yes=Let("out",C("unmodified",*args),C("copytail",V("out"),V("out")))
        r["xorrows"]=params,check(V("a"),k,yes,body)
    if style=="compact-trim":
        r["emit"]=("b r",seq(V("r"),if_bit(V("b"),V("r"),cons(V("b"),V("r"))),
                               "_has",cons(V("b"),V("r"))))
    x=V("acc")
    num=if_bit(H(V("p")),A(x,x),A(A(x,x),L(1)))
    r["encodebits"]=("bits acc",seq(V("bits"),V("acc"),"p",
                                C("encodebits",B(V("p")),num)))
    main=Let("zero",zbit(),Let("one",obit(),
               Let("ra",bits_expr(healthy_a),Let("rb",bits_expr(healthy_b),
                   Let("res",C("xorrows",V("ra"),V("rb"),V("zero"),V("one")),
                       C("encodebits",V("res"),L(1)))))))
    r["main"]="t",main
    replace(template,r)
    template["selection"][1]=next(s for s,row in template["program"]["definitions"]["main"]["sites"].items()
                                  if row[:2]==["call","encodebits"])
    return template

def expected_at(k):
    # Prefix 1 preserves leading zeros (hence the count as well as bits).
    # correct = 0,1,0^(k-2),1; drop removes last bit, repeat appends it.
    n=(1<<(k+1))+(1<<(k-1))+1
    return [n,n//2,n*2+1,n+(1<<k)]

def main():
    a=ArgumentParser(description=__doc__)
    a.add_argument("--k",type=int,default=2)
    a.add_argument("--preferred",action="store_true")
    a=a.parse_args()
    style="sym-special" if a.preferred else "compact-trim"
    rows=[]
    q=Path("preferred/fault-fixtures" if a.preferred else "fault-fixtures")
    q.mkdir(exist_ok=True)
    for (kind,_),want in zip(PROBE_CASES,expected_at(a.k)):
        d=dd_probe(kind,k=a.k,style=style)
        calibrated=M.evaluate(d)
        assert calibrated["status"]=="returned" and calibrated["answer"]==want,(kind,calibrated["answer"],want)
        exact=dd_probe(kind,calibrated["debit"],k=a.k,style=style)
        x=M.evaluate(exact)
        assert x["status"]=="returned" and x["answer"]==want and x["available"]=={"W":0,"C":0}
        path=q/f"{kind}.json"
        enc=encode(exact)
        path.write_text(enc)
        rows.append(dict(variant=kind,path=str(path),sha256=sha256(enc.encode()).hexdigest(),
                         encoded_natural=x["answer"],debit=x["debit"],paid_steps=x["paid_steps"],
                         depth=x["greatest_open_frames"],selected=x["linked_exact_sample"]))
        print(kind,x["answer"],x["debit"],x["paid_steps"],x["greatest_open_frames"])
    assert len({r["encoded_natural"] for r in rows})==4
    Path("preferred/FAULTS.json" if a.preferred else "FAULTS.json").write_text(
        json.dumps(rows,indent=2)+"\n")
if __name__=="__main__": main()
