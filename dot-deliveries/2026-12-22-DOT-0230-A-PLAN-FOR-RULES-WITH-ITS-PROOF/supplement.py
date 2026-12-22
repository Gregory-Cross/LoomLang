from panel import configs, A, L, C, F, R, T, LET, tag, pat, EMPTY
from compare import compare
from collections import Counter
from hashlib import sha256
import json
def unguard(e):
    t,*p=e
    if t in ("lit","local"): return e
    if t=="call": return (t,p[0],tuple(map(unguard,p[1])),())
    if t=="case": return (t,p[0],p[1],unguard(p[2]))
    if t=="tuple": return (t,tuple(map(unguard,p[0])))
    if t=="let": return (t,p[0],unguard(p[1]),unguard(p[2]))
    if t=="analysis": return (t,unguard(p[0]),p[1],tuple((j,b,unguard(x)) for j,b,x in p[2]),unguard(p[3]))
    raise AssertionError(t)
def mirrored():
    for key,defs,inp in configs():
        if key[3]>=7:
            yield key,{f:(params,unguard(body) if body else None,tuple((h,unguard(b)) for h,b in heads)) for f,(params,body,heads) in defs.items()},inp
def special():
    failing=F("fail",L(tag("a",1,EMPTY)))
    def nested(subject):
        return A(A(subject,"a",((0,"inner0",L(tag("a",1,3))),),L(8)),"a",((1,"outer1",R("outer1")),),L(9))
    for i,subject in enumerate((L(tag("a",0,EMPTY)),failing)):
        yield ("special",2*i),{"root":(("e",),nested(subject),()),"fail":(("x",),None,(((pat(("a",0)),),L(0)),))},0
    for i,val in enumerate((tag("a",0,EMPTY),tag("a",1,EMPTY),tag("a",2,EMPTY))):
        testheaded=(((pat(("a",0)),),L(tag("truth",1,EMPTY))),((pat(("a",1)),),L(tag("truth",0,EMPTY))))
        yield ("special",4+2*i),{"root":(("e",),F("f",R("e"),guards=(("membership(1)","test",(0,)),)),()),
          "f":(("x",),None,(((pat(var="x1"),),R("x1")),)),"test":(("t",),None,testheaded)},val
    desc=A(R("payload"),"a",((1,"branch",F("r",R("branch"))),),L(6))
    val=tag("a",1,tag("a",1,tag("a",0,EMPTY)))
    yield ("special",10),{"root":(("e",),F("ret",F("r",R("e"))),()),
        "r":(("arg",),None,(((pat(var="payload"),),desc),)),"ret":(("x",),R("x"),())},val
def main():
    reports={}
    for label,panel in (("unguarded_mirror",mirrored()),("special",special())):
        counts=Counter(); h=sha256()
        for key,defs,inp in panel: compare(key,defs,inp,counts,h,hookrows=label=="special")
        reports[label]={"counts":dict(sorted(counts.items())),"normalized_observation_stream_sha256":h.hexdigest()}
        print(label,json.dumps(reports[label],sort_keys=True),flush=True)
    with open("SUPPLEMENT-COUNTS.json","w") as f: json.dump(reports,f,indent=2,sort_keys=True);f.write("\n")
if __name__=="__main__":main()
