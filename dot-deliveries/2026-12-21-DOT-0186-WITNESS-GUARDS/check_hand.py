"""Check the transcribed hand equations against the frozen semantic outputs."""
import csv,json,sys
from pathlib import Path
from collections import Counter
def c(code):
    if code in ("0","1"):
        return int(code)
    if code=="v7":
        return ["case","ch0",1,c("ch0.0")]
    if code in ("ch0.0","ch0.1"):
        return ["case","ch0",int(code[-1]),["tuple",[]]]
    raise ValueError(code)

def main():
    pp=Path(sys.argv[1] if len(sys.argv)>1 else "B15-PREDICTIONS-V1.json")
    pred=json.loads(pp.read_text())
    table=list(csv.DictReader(open("HAND-B15.tsv"),delimiter="\t"))
    starts=json.loads(Path("../inputs/reference/ocaml/b15-program-starts.json").read_text())
    docs={x["start"]:x for x in starts}
    by={r["start"]:r for r in table}
    assert len(pred)==2*len(by)==84
    counts=Counter()
    for v in pred:
        r=by[v["start"]]; w=int(r["work_paid"]); out=r["outcome"]
        p=v["public"]; d=docs[v["start"]]; ledger=v["private"]
        if out=="pre-entry":
            assert v["class"]==out and p["report"]["subject"]==r["content_or_nearest_target"] and p["report"]["cause"]==r["check_or_stop"],(r,p)
            assert "selected" not in p and ledger is None
        else:
            assert len(ledger["paid"])==w, (r,p,w)
            avail=[d["grant"]["W"]-w,0]
            assert ledger["pair"]==avail
            if v["observer"]=="linked-exact":
                assert p["selected"]=={"debit":[1,0] if out=="return" else [0,0],"available":avail},(r,p)
            if out=="return":
                assert p["result"]==c(r["content_or_nearest_target"])
            elif out in ("stop","exhausted"):
                assert p["stop"]==("work" if out=="stop" else "result-check-allowance")
                key=ledger["terminal"]["key"]
                assert r["check_or_stop"]==".".join(key[:2])+"@"+str(key[2]),(r,key)
            else:
                f=p["failure"]
                assert f["definition"]==r["content_or_nearest_target"] and f["kind"]==out and f["held"]==[],(r,p)
                if out=="guard":
                    ar,ty,i=r["check_or_stop"].split(":")
                    assert f["check"]==[ty,int(i)],(r,p)
                    if ar!="ch":
                        assert f["args"][0]==c(ar)
                    if r["start"] in ("G02","G03","G09","G13"):
                        argpairs={"G02":("ch0.1","ch0.1"),"G03":("ch0.0","ch0.0"),"G09":("ch0.1","ch0.0"),"G13":("ch0.1","0")}
                        assert f["args"]==[c(x) for x in argpairs[r["start"]]]
                elif out=="result":
                    assert f["args"]==[c(r["check_or_stop"])] and f["check"]=="result"
                elif out=="unmatched":
                    assert f["args"]==[c("ch0.0" if r["start"]=="G12" else "ch0.1")]
        counts[(v["observer"],out)]+=1
    print("42 independent hand rows, 84 purchases; exact outcome, grant settlement, nearest origin if specified and sample pass")
    for key in sorted(counts):
        print(key[0],key[1],counts[key])
    print("one observer paid",sum(int(x["work_paid"]) for x in table))
if __name__=="__main__":
    main()
