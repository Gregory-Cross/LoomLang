"""Statements 2, 3, 5, 6 and 1 on random programs; 2 and 3 on the image itself."""
import collections,copy,random,sys,time
from random_check import *
def scrub(lines,what):
    """drops from every record line what the statement allows to differ"""
    out=copy.deepcopy(lines)
    for l in out:
        if what=="observer":
            l.pop("observer",None)
            for a in l.get("private_projection_accesses",[]): a.pop("observer",None)
            if "projection" in l: l["projection"].pop("linked_exact",None); l["projection"].pop("sample",None); l["projection"].pop("exact",None)
        if what=="limit":
            if "start_context" in l: l["start_context"]["grant"].pop("L")
            for f in l.get("fragments",[]):
                if f["phase"]=="LiveCheck": f.pop("limit")
    return out
def main(a,b):
    t=time.time(); C=collections.Counter(); keys=collections.Counter(); smallest={}
    for seed in range(a,b):
        if time.time()-t>85: print("CAPPED at seed",seed); break
        rnd=random.Random(seed+10**6)
        d=envelope(program(seed)); r=Run(d).go()
        if rnd.random()<.6:
            sc=random_stop(d,r,rnd)
            if sc: d["context"]["schedule"]=sc; r=Run(d).go()
        code,ample,err,_=run(IM,d)
        if code: C["not admitted"]+=1; continue
        C["starts"]+=1; kind=" ".join(str(x) for x in r.end[:2]) if r.end[0] in("refused","stop") else r.end[0]
        N=ample[-1]["largest_alive"]; need=max(N,r.holdpeak)
        # 1
        rho=max(room(x) for x in d["program"]["definitions"].values())
        assert N==0 or N<=rho*(r.w+1)/2+min(r.c,(r.w-1)/2),(seed,N)
        # 3
        d1=copy.deepcopy(d); d1["grant"]["L"]=N; x=run(IM,d1)[1]
        same_=scrub(x,"limit")==scrub(ample,"limit"); C[("L=N same record",kind,same_)]+=1
        if not same_:
            assert r.end==("stop","hold") and r.holdpeak>N and ending(x)==("stop",{"axis":"live"})
            sz=sum(len(D["sites"]) for D in d["program"]["definitions"].values()); smallest.setdefault(sz,(seed,d["context"]["schedule"],N,r.holdpeak))
        d1["grant"]["L"]=need; assert scrub(run(IM,d1)[1],"limit")==scrub(ample,"limit"); C["L=N' same record"]+=1
        for L in sorted({need-1,rnd.randrange(0,need) if need else -1}):
            if L<0: continue
            d1["grant"]["L"]=L; x=run(IM,d1)[1]; assert ending(x)==("stop",{"axis":"live"}),(seed,L); C[("L<N' refused by L",kind)]+=1
            # 5: at the first event of the ample run whose sum is above L, and the record before it is the same
            first=[i for i,l in enumerate(ample) if l["kind"]=="private-event" for f in l["fragments"] if f["phase"]=="LiveCheck" and int(f["values"])+int(f["rooms"])+int(f["growth"])>L][0]
            assert scrub(x[:first],"limit")==scrub(ample[:first],"limit") and x[first]["phase"]=="LiveCheck"
        # larger W and C also, when nothing refused
        if r.end[0]!="refused":
            d1=copy.deepcopy(d); d1["grant"]={"W":d["grant"]["W"]+rnd.randrange(9),"C":d["grant"]["C"]+rnd.randrange(9),"L":need+rnd.randrange(9)}
            r1=Run(d1).go(); assert (r1.events,r1.end,r1.peak)==(r.events,r.end,r.peak); C["larger W, C, L"]+=1
        # 2
        D=rnd.choice([("main","entry",rnd.randrange(1,3))]+[(e[0],e[1],rnd.randrange(1,4)) for e in r.events[:20]]) if rnd.random()<.8 else ("main","nowhere",1)
        d1=copy.deepcopy(d); d1["selection"]=list(D); d1["grant"]["L"]=rnd.choice([need,max(0,need-1),need+5])
        o=run(IM,d1)[1]; l=run(IM,d1,"linked-exact")[1]
        if D[1]=="nowhere": C[("bad selection: linked-exact runs",l[-1]["kind"]!="pre-entry","ordinary runs",o[-1]["kind"]!="pre-entry")]+=1
        else:
            for k in set(l[-1]["projection"])^set(o[-1]["projection"]): keys[k]+=1
            assert o[-1]["largest_alive"]==l[-1]["largest_alive"]
            a_,b_=scrub(o,"observer"),scrub(l,"observer")
            for y in (a_,b_):
                for k in list(y[-1]["projection"]):
                    if k in set(l[-1]["projection"])^set(o[-1]["projection"]): del y[-1]["projection"][k]
            C[("observers: same record otherwise",a_==b_)]+=1
        # 6
        q=Run(d,"last",L=need,strict=False).go()
        assert (q.events,q.end)==(r.events,r.end) and q.peak<=r.peak,(seed,q.end,r.end); C[("last read fits too, smaller",q.peak<r.peak)]+=1
    for k,v in sorted(C.items(),key=str): print(v,k)
    print("members only linked-exact has:",dict(keys)); 
    for k in sorted(smallest)[:2]: print("smallest hold case",k,smallest[k])
main(int(sys.argv[1]),int(sys.argv[2]))
