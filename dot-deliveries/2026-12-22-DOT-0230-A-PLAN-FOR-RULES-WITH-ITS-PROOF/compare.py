"""Run exact finite rectangles and report original observations, no repo imports."""
from collections import Counter
from hashlib import sha256
import json
import time
from panel import configs,tails,annotate,F,L,R,A,tag,EMPTY
from model_recursive import run as recursive
from model_machine import run as machine

def digest(x): return sha256(json.dumps(x,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
def compare(key,defs,inp,stats,h,hookrows=False):
    cfg=annotate(defs)
    # Choose a written priced read or call from stable syntax; no evaluation used.
    selected=("root.entry",1) if sum(x for x in key if type(x) is int)%2==0 else ("root.r.0",1)
    if key[0]=="tail": selected=("t.r.2.1",2)
    if key[0]=="hook": selected=("root.r.0",1)
    def once(grant,hook=None):
        a=recursive(cfg,inp,grant,selected,hook); b=machine(cfg,inp,grant,selected,hook)
        if a!=b:
            with open("MISMATCH.jsonl","a") as f: f.write(json.dumps((key,grant,selected,hook,a,b))+"\n")
            raise AssertionError((key,grant,hook))
        stats["checks"]+=1; stats["outcome:"+a[0][0]]+=1
        stats["sample:paid" if a[-1][0]!=(0,0) else "sample:zero"]+=1
        for r in a[3]:
            stats["record:"+r[0]]+=1
            if r[0]=="select":
                stats["path:"+str(r[4])]+=1
            if r[0]=="head":
                stats["head:"+r[-2]]+=1
            if r[0]=="transfer" and r[-1]: stats["self_tail"]+=1
        h.update(bytes.fromhex(digest((key,grant,hook,a))))
        return a
    funded=once((128,64)); w=128-funded[1][0]; c=64-funded[1][1]
    if funded[0][0]=="cut": raise AssertionError(("funded too small",key))
    for W in range(w+1):
        for C in range(c+1): once((W,C))
    stats["programs"]+=1; stats["largest_fullW"]=max(stats["largest_fullW"],w); stats["largest_fullC"]=max(stats["largest_fullC"],c)
    if hookrows:
        for rec in funded[3]:
            if rec[0]=="quote":
                for phase in ("before","hold","commit"):
                    once((128,64),(rec[1],rec[2],phase))
                    stats["scheduled"]+=1
def main():
    start=time.monotonic(); reports={}
    allprograms=set()
    for group in ("E3","guard","tail","hook"):
        stats=Counter(); h=sha256()
        if group=="E3": panel=(x for x in configs() if x[0][3]<7)
        elif group=="guard": panel=(x for x in configs() if x[0][3]>=7)
        elif group=="tail": panel=tails()
        else:
            panel=((("hook",i),d,v) for i,(k,d,v) in enumerate(configs()) if i in (0,50,107,121,133,287,319,513,1268,2368))
        for key,defs,inp in panel:
            if group in ("E3","guard"):
                x=digest(defs); assert x not in allprograms
                allprograms.add(x)
            compare(key,defs,inp,stats,h,hookrows=group in ("tail","hook"))
        reports[group]={"counts":dict(sorted(stats.items())),"normalized_observation_stream_sha256":h.hexdigest()}
        print(group,json.dumps(reports[group],sort_keys=True),flush=True)
    assert len(allprograms)==5120
    print("distinct_nested_programs",len(allprograms),"elapsed_seconds",round(time.monotonic()-start,3))
    with open("COUNTS.json","w") as f: json.dump(reports,f,indent=2,sort_keys=True); f.write("\n")
if __name__=="__main__": main()
