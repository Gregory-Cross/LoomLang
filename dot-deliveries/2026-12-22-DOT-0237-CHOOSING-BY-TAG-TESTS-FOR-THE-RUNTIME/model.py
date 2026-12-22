"""Healthy normalized logical model of a small subset of the E3 proposed semantics.
No runtime slots, physical memory operations, native code or malformed input generation.
"""
from dataclasses import dataclass

class End(Exception):
    def __init__(self,reason):self.reason=reason

def out(v):
    if isinstance(v,int):return v
    if v[0]=="tuple":return ["tuple",[out(x) for x in v[1]]]
    return ["case",v[1],v[2],v[3],out(v[4])]
def h(v):return max(1,v.bit_length()) if isinstance(v,int) else 1

@dataclass(frozen=True)
class Obtained:
    v: object
    name: object
    producer: int
    origin: object

def eval_start(start,grant,selection):
    defs=start["program"]["definitions"]; choices={"option":2,"order":3,"truth":2,**start["declarations"]}
    table={}; decoded={}; serial=1
    for name,s in start["pool"].items():
        if isinstance(s,int):v=s
        elif s[0]=="tuple":v=("tuple",tuple(decoded[n] for n in s[1]))
        else:v=("case",s[1],s[2],s[3],decoded[s[4]])
        assert v not in table
        decoded[name]=v;table[v]=["canonical","natural-zero"] if v==0 else ["pool",name]
    none=("case","option",2,0,("tuple",()))
    assert none in table
    remaining=list(grant);events=[];structures=[];visits={};analysis_visits={};used=set();bindings=[];nextact=1
    def structure(kind,**kw): structures.append({"kind":kind,"prefix":paid_count(),**kw})
    def paid_count():return sum(e["status"]=="paid" for e in events)
    def emit(d,i,act,op,q,detail):
        nonlocal serial
        assert len(events)<128
        key=(d,i);visit=visits.get(key,0)+1;visits[key]=visit
        before=remaining[:];delta=[max(0,q[k]-before[k]) for k in range(2)];ok=delta==[0,0]
        if ok:
            for k in range(2):remaining[k]-=q[k]
        e={"def":d,"site":i,"act":act,"visit":visit,"op":op,"quote":list(q),"before":before,"after":remaining[:],"deficit":delta,"status":"paid" if ok else "cut","debit":list(q) if ok else [0,0],"ordinal":paid_count()+1 if ok else None,"detail":detail}
        events.append(e)
        if not ok:raise End({"stop":{"axis":"work" if delta[0] else "construction"}})
        return e
    def obtain(v,e,origin=None):
        assert v in table
        if origin is None:origin=["commit",e["ordinal"]]
        e["result"]=out(v);e["name"]=table[v];return Obtained(v,table[v],e["ordinal"],origin)
    def form(v,e):
        nonlocal serial
        hit=v in table
        if not hit:table[v]=["formed",serial];serial+=1
        e["interned"]=hit;return obtain(v,e)
    def bind_env(env,act,entries,kind):
        # Proposed *lexical* obligation label, no implementation of physical ownership.
        ext={**env,**entries}
        for k,x in entries.items():bindings.append({"action":"scope-enter","act":act,"kind":kind,"binder":k,"value":out(x.v)})
        return ext
    def leave(act,entries,kind):
        for k in reversed(tuple(entries)):bindings.append({"action":"scope-exit","act":act,"kind":kind,"binder":k})
    def match(p,v,path,probe):
        if p[0]=="var":
            probe.append({"path":path,"kind":"variable","match":True})
            return {p[1]:v}
        want=("case",p[1],choices[p[1]],p[2])
        ok=not isinstance(v.v,int) and v.v[:4]==want
        probe.append({"path":path,"kind":"tag","match":ok})
        if not ok:return None
        payload=v.v[4]
        if not p[3]:
            good=payload==("tuple",());probe.append({"path":path+[0],"kind":"empty-payload","match":good});return {} if good else None
        return match(p[3][0],Obtained(payload,table[payload],v.producer,v.origin),path+[0],probe)
    def execute_def(d,args,act,depth,creator,incoming):
        definition=defs[d]
        if "root" in definition:
            env={f"{d}.{p}":v for p,v in zip(definition["parameters"],args)}
            ext=bind_env({},act,env,"parameter")
            try:return ev(d,definition["root"],ext,act,depth,creator,True)
            finally:leave(act,env,"parameter")
        attempts=[]
        for k,r in enumerate(definition["rules"]):
            temp={};probe=[];fail=None
            for j,(pat,v) in enumerate(zip(r["patterns"],args),1):
                subst=match(pat,v,[j],probe)
                if subst is None:fail=j;break
                temp.update(subst)
            attempts.append({"rule":k,"fail_position":fail,"probes":probe,"discarded":list(temp) if fail else []})
            if fail is None:
                entries={f"{d}.r{k}.{var}":x for var,x in temp.items()}
                structure("matcher",defn=d,act=act,incoming=incoming,selected=k,attempts=attempts,substitution={k:out(v.v) for k,v in entries.items()})
                ext=bind_env({},act,entries,"pattern")
                try:return ev(d,r["body"],ext,act,depth,creator,True)
                finally:leave(act,entries,"pattern")
        structure("matcher",defn=d,act=act,incoming=incoming,selected=None,attempts=attempts,substitution={})
        raise End({"failure":{"definition":d,"arguments":[out(x.v) for x in args],"held":[]}})
    def ev(d,i,env,act,depth,creator,tail):
        nonlocal nextact
        item=defs[d]["sites"][i];op,*xs=item
        if op=="local":
            v=env[xs[0]]
            e=emit(d,i,act,"local",(1,0),{"binder":xs[0]})
            return obtain(v.v,e)
        if op=="literal":
            e=emit(d,i,act,"literal",(1,0),{"label":xs[0]})
            return obtain(decoded[xs[0]],e)
        if op=="let":
            x=ev(d,xs[0],env,act,depth,creator,False);entries={f"{d}.{i}":x}
            structure("let",defn=d,site=i,act=act,value=out(x.v))
            ext=bind_env(env,act,entries,"let")
            try:return ev(d,xs[1],ext,act,depth,creator,tail)
            finally:leave(act,entries,"let")
        if op=="tuple":
            vs=[ev(d,j,env,act,depth,creator,False) for j in xs[0]]
            e=emit(d,i,act,"tuple",(sum(h(x.v) for x in vs)+len(vs)+1,len(vs)+1),{"fields":[out(x.v) for x in vs],"origins":[x.origin for x in vs]})
            return form(("tuple",tuple(x.v for x in vs)),e)
        if op=="case":
            x=ev(d,xs[2],env,act,depth,creator,False)
            e=emit(d,i,act,"case",(h(x.v)+2,2),{"choice":xs[0],"alternative":xs[1],"payload":out(x.v),"origin":x.origin})
            return form(("case",xs[0],choices[xs[0]],xs[1],x.v),e)
        if op=="case_of":
            key=(d,i);vv=analysis_visits.get(key,0)+1;analysis_visits[key]=vv
            structure("enter",defn=d,site=i,act=act,visit=vv)
            try:x=ev(d,xs[0],env,act,depth,creator,False)
            except End as ex:
                if "stop" in ex.reason:structure("subject-cut",defn=d,site=i,act=act,visit=vv)
                raise
            name,arms,otherwise=xs[1:]
            if isinstance(x.v,int) or x.v[:3]!=("case",name,choices[name]):
                structure("select",defn=d,site=i,act=act,visit=vv,route="outside",ordinal=None,position=None,subject=out(x.v),payload_reads=0)
                return Obtained(none,table[none],x.producer,["outside",d,i,vv,x.origin])
            for k,(j,body) in enumerate(arms):
                if j==x.v[3]:
                    payload=x.v[4];binder=f"{d}.{i}.b{k}"
                    entry={binder:Obtained(payload,table[payload],x.producer,x.origin)}
                    structure("select",defn=d,site=i,act=act,visit=vv,route="arm",ordinal=j,position=k,subject=out(x.v),payload_reads=1,binder=binder,payload=out(payload))
                    ext=bind_env(env,act,entry,"arm")
                    try:return ev(d,body,ext,act,depth,creator,tail)
                    finally:leave(act,entry,"arm")
            assert otherwise is not None
            structure("select",defn=d,site=i,act=act,visit=vv,route="else",ordinal=x.v[3],position=None,subject=out(x.v),payload_reads=0)
            return ev(d,otherwise,env,act,depth,creator,tail)
        if op=="call":
            f,sites=xs;args=[ev(d,j,env,act,depth,creator,False) for j in sites]
            witnesses=[v.producer for v in args]
            assert len(witnesses)==len(set(witnesses)) and all(p not in used and 0<p<=paid_count() for p in witnesses)
            used.update(witnesses)
            try:e=emit(d,i,act,"call",(1,0),{"target":f,"arguments":[out(v.v) for v in args],"witnesses":witnesses,"origins":[v.origin for v in args]})
            except End:
                if "rules" in defs[f]:structure("unreached-matcher",defn=f,caller=d,site=i)
                raise
            jump=f==d and tail
            new=nextact;nextact+=1;source=e["ordinal"];newcreator=creator if jump else source
            structure("transfer",target=f,source=source,act=new,depth=depth+(not jump),mode="jump" if jump else "call",creator=newcreator,incoming=source,arguments=[out(v.v) for v in args])
            # The Python recursion here evaluates an abstract transition; it is not a physical tail frame.
            v=execute_def(f,args,new,depth+(not jump),newcreator,source)
            return Obtained(v.v,v.name,source,["commit",source])
        raise AssertionError(op)
    ordinary={"public_actions":[],"later_readable_state":{}}
    try:
        e=emit("main","entry",0,"entry",(1,0),{})
        x=obtain(decoded[start["input"]],e)
        v=execute_def("main",[x],0,0,None,None)
        ordinary["result"]=out(v.v)
    except End as ex:ordinary.update(ex.reason)
    selected=next((e for e in events if [e["def"],e["site"],e["visit"]]==list(selection) and e["status"]=="paid"),None)
    linked={**ordinary,"selected_debit":selected["debit"] if selected else [0,0],"available":selected["after"] if selected else remaining[:]}
    assert all(remaining[k]+sum(e["debit"][k] for e in events)==grant[k] for k in range(2))
    assert all(remaining[k]>=0 for k in range(2))
    # Lexical bookkeeping only: the model's entered scopes leave even on abstract end.
    counts={}
    for b in bindings:
        key=(b["act"],b["binder"],b["kind"]);counts[key]=counts.get(key,0)+(1 if b["action"]=="scope-enter" else -1)
        assert counts[key]>=0
    assert not any(counts.values())
    return {"ordinary":ordinary,"linked":linked,"events":events,"structures":structures,"lexical":bindings,"final":remaining,"paid":paid_count()}
