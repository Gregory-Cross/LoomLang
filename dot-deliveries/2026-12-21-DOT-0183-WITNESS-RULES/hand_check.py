"""Literal worked cases from the input sheet, not computed by model.py."""
import json
from pathlib import Path
from collections import Counter

def t(*fields):
    return {"tuple":list(fields)}
def c(q,k,v):
    return {"case":[q,k,v]}
def workstop(site,visit,activation,paid):
    return ("stop","work",paid,(0,0),(0,0),(site,visit,activation))
def good(v,w):
    return ("result",v,w,(1,0),(0,0),None)
def fail(d,args,paid,remain):
    return ("failure",{"definition":d,"arguments":args,"held":[]},paid,(0,0),(remain,0),None)
def pre(kind,locus):
    return ("pre-entry",kind,locus)
e=t()
A=c("ch0",1,2)
B=c("ch1",1,2)
U=c("ch0",0,e)
T=c("ch1",0,5)
F=c("ch0",1,B)
# Source: CASES-MATCH 33–59, 77–115, 119–183. Under MATCH 17–19,
# 25–36 each entered start has its top and then one unit each reached
# leaf/call. Every successful fixed start ends with the selected read.
hands={
    "G08":good(T,6),          # r0 binds x0=2 then fails at position 2; r1.x1 is ch1.0(5)
    "G01":good(2,5),          # empty payload admits first null-field constructor
    "G02":good(5,5),          # ordinal differs; fallback literal
    "G03":good(5,5),          # nested ch0.1/ch1.0 extracts the inner natural
    "G04":good(B,5),          # inner ordinal wrong; next head returns whole inner case
    "G05":good(U,5),          # both ch0.1 heads fail; variable retains whole argument
    "G06":good(2,5),          # non-case fails constructor; wildcard binds existing natural
    "G07":good(2,6),          # two constructor positions match, r0.x0 is payload
    "G09":good(5,6),          # first position fails both constrained heads
    "G10":good(5,5),          # option.0 empty payload, first literal
    "G11":good(2,5),          # option.1, second rule returns payload
    "G12":fail("d1",[A],3,2), # paid one-arg unmatched; no final local
    "G13":good(2,5),
    "G14":fail("d1",[A,5],4,2),# retain both obtained positions in written order
    "G15":good(5,6),
    "G16":fail("d1",[F],3,2), # deepest ordinal mismatch after outer matches
    "G17":good(5,5),
    "G18":fail("d1",[U],3,2), # wrong choice, even though arity/count agree
    "G19":fail("d1",[2],3,2),
    "G20":fail("d2",[A],5,2), # d1 matched/paid, then d2 fails; keep nearest d2 identity
    "G21":good(2,7),
    "G22":good(5,8),          # successful inner call; use its caller-site Commit, then second argument
    "G23":fail("d1",[A],3,5), # failed first argument suppresses later literal and d2 quote
    "G24":good(5,8),          # written order changed: literal, then inner call
    "G25":fail("d1",[A],4,4), # prior literal already paid; no enclosing call quote
    "G26":good(2,9),          # two recursive calls, each local+call; fresh activations and global visits
    "G27":good(B,7),          # one recursive descent; fallback returns the inner case unchanged
    "G28":workstop(("d0","n2"),1,1,2),
    "G29":workstop(("d0","n3"),1,1,1),
    "G30":workstop(("d0","n2"),1,1,2),
    "G31":workstop(("d0","n0"),1,1,4),
    "G32":workstop(("d0","n0"),1,1,5),
    "G33":workstop(("d1","n1"),2,3,5),
    "G34":workstop(("d0","n5"),1,1,1),
    "G35":workstop(("d0","n5"),1,1,2),
    "G36":workstop(("d1","n0"),1,2,4),
    "G37":pre("empty-rule-list",["definition","d1"]),
    "G38":pre("duplicate-head-variable",["rule-head","d1",0]),
    "G39":pre("undeclared-pattern-choice",["rule-head","d1",0]),
    "G40":pre("pattern-ordinal-out-of-range",["rule-head","d1",0]),
    "G41":pre("head-arity",["rule-head","d1",0]),
    "G42":pre("unadmitted-handle",["handle","A02","h0"]),
    "G43":pre("missing-grant",["export","b","C"]),
}

def main():
    pack=json.loads(Path("B14-PREDICTIONS-V1.json").read_text())
    assert [r["id"] for r in pack]==list(hands)
    hist=Counter()
    for row in pack:
        k,*rest=hands[row["id"]]
        hist[k]+=1
        for obs in ("ordinary","linked-exact"):
            v=row[obs]
            if k=="pre-entry":
                cause,locus=rest
                assert v["disposition"]=="pre-entry" and v["ground"]["cause"]==cause and v["ground"]["locus"]==locus and "projection" not in v,(row["id"],obs)
                continue
            value,paid,debit,avail,cut=rest
            assert v["disposition"]=="entered" and v["projection"][k]==value and v["paid_steps"]==paid and tuple(v["available"])==avail,(row["id"],obs)
            if obs=="linked-exact":
                assert tuple(v["projection"]["selected_debit"])==debit and tuple(v["projection"]["available"])==avail
            if cut is not None:
                site,visit,a=cut
                hit=[q for q in v["private"] if q.get("axis")]
                assert len(hit)==1 and hit[0]["site"]==list(site) and hit[0]["visit"]==visit and hit[0]["activation"]==a
    print(json.dumps({"starts":len(pack),"observations":2*len(pack),"dispositions":dict(hist)},sort_keys=True))
if __name__=="__main__":
    main()
