"""B15 source-derived desk model. Logical observables, not native byte records."""
from __future__ import annotations
import json, re, sys
from pathlib import Path
from dataclasses import dataclass

EMPTY=("tuple", ())
NONE=("case","option",2,0,EMPTY)
TRUE=("case","truth",2,1,EMPTY)
FALSE=("case","truth",2,0,EMPTY)
BUILTIN={"option":2,"order":3,"truth":2}
MAX_EVENTS=192
MAX_DEPTH=48

class Outside(Exception):
    pass
class BadDocument(Exception):
    pass
class End(Exception):
    def __init__(self,public,loc,role):
        self.public=public
        self.loc=loc
        self.role=role

@dataclass(frozen=True)
class Value:
    val: object
    ref: str
    witness: int | None
    producer: object
    def obj(self):
        return {"ref":self.ref,"witness":self.witness,"producer":self.producer}

def content(v):
    if type(v) is int:
        return v
    if v[0]=="tuple":
        return ["tuple",[content(k) for k in v[1]]]
    return ["case",v[1],v[3],content(v[4])]

def qarg(v):
    if type(v) is int:
        return max(1,v.bit_length())
    if v[0]=="tuple" or v==NONE:
        return 1
    raise Outside("unbound B4 formation argument contribution")

def con(v):
    return type(v) is tuple and len(v)==5 and v[0]=="case"

def body_sites(node):
    op=node[0]
    if op=="call":
        return tuple(node[2])
    if op=="let":
        return tuple(node[1:])
    if op=="tuple":
        return tuple(node[1])
    if op=="case":
        return (node[3],)
    if op=="case_of":
        return (node[1],)+tuple(b for _,b in node[3])+((node[4],) if node[4] else ())
    if op in ("local","literal"):
        return ()
    raise BadDocument("unmodeled written form "+str(op))

class Model:
    def __init__(self,doc,observer):
        self.x=doc
        self.observer=observer
        self.ctx=doc["context"]
        self.defs=doc["program"]["definitions"]
        self.entry=doc["program"]["entry"]
        self.decls=dict(BUILTIN)
        self.ambiguous=set()
        self.cat={}
        self.index={}
        self.next_ref=1
        self.rec=[]
        self.events=[]
        self.paid=[]
        self.used=set()
        self.visits={}
        self.activation=0
        self.depth=0
        self.peak=0
        self.sample=None
        self.current={"W":doc.get("grant",{}).get("W"),"C":doc.get("grant",{}).get("C")}
        self.grant=dict(self.current)
        self.selected=tuple(doc["selection"])
        self.void_prefix=False

    def record(self,tag,**kw):
        self.rec.append({"type":tag,**kw})

    def catalogue(self,ref,anc=()):
        if ref in self.cat:
            return self.cat[ref]
        if ref in anc or len(anc)>=20:
            raise BadDocument("cyclic or too-deep desk catalogue")
        if ref not in self.x["pool"]:
            raise BadDocument("unresolved catalogue reference")
        x=self.x["pool"][ref]
        if type(x) is int and x>=0:
            v=x
        elif x[0]=="tuple":
            v=("tuple",tuple(self.catalogue(p,anc+(ref,)) for p in x[1]))
        elif x[0]=="case":
            v=("case",x[1],x[2],x[3],self.catalogue(x[4],anc+(ref,)))
        else:
            raise BadDocument("unmodeled catalogue value")
        self.cat[ref]=v
        return v

    def key(self,d,s,v):
        return [d,s,v]

    def allocate(self):
        self.activation+=1
        return self.activation

    def visit(self,d,s):
        p=(d,s)
        n=self.visits.get(p,0)+1
        self.visits[p]=n
        return n

    def grounds(self):
        guards=[]
        test_defs=set()
        reasons=[]
        def add(cause,locus):
            reasons.append({"subject":self.ctx["program"],"locus":locus,"cause":cause,"phase":"pre-entry"})
        decl=self.x["declarations"]
        for k,n in (dict.items(decl) if type(decl) is dict else decl):
            if k in self.decls or k in self.ambiguous:
                self.ambiguous.add(k)
                add("repeated-choice",["choice",k])
            else:
                self.decls[k]=n
        if self.ctx["descriptors"]["profile"]!="b4-pair":
            add("unknown-profile",["export",self.ctx["export"]])
        if self.ctx["scope"]!="serial-root" or self.ctx["schedule"]!="no-external-interruption":
            raise Outside("unbound scope or interruption schedule")
        if self.x["guard_mode"]!="supplied-membership" or self.x["rule_mode"]!="guard-free-first-match":
            raise Outside("unbound guard/rule mode")
        for a,b in self.current.items():
            if b is None:
                add("missing-"+a.lower()+"-grant",["export",self.ctx["export"]])
        offers=self.x["offered"]
        if len(offers)!=1 or len(self.defs[self.entry]["parameters"])!=1:
            raise BadDocument("needs one offered handle and unary entry")
        h=offers[0]
        if h not in self.x["admissions"]:
            add("unadmitted-handle",["admission-map",self.ctx["admission_map"],h])
        for ref in self.x["pool"]:
            self.catalogue(ref)
        for ref,v in self.cat.items():
            if v in self.index and self.index[v]!=ref:
                raise BadDocument("duplicate content definitions")
            self.index[v]=ref
        self.index.setdefault(EMPTY,"builtin:empty")
        self.index.setdefault(NONE,"builtin:none")
        roots=[]
        if h in self.x["admissions"]:
            roots.append((["admission-map",self.ctx["admission_map"],h],self.x["admissions"][h]))
        def root_check(v,where):
            if con(v):
                if v[1] not in self.ambiguous:
                    if self.decls.get(v[1])!=v[2]:
                        add("unadmitted-choice-descriptor",where)
                    if not 0<=v[3]<v[2]:
                        add("unadmitted-ordinal",where)
                root_check(v[4],where)
            elif type(v) is tuple and v[0]=="tuple":
                for child in v[1]:
                    root_check(child,where)
        def pat_vars(p,loc):
            if p[0]=="var":
                return [p[1]]
            if p[0]!="con" or len(p[3])>1:
                raise BadDocument("constructor pattern shape")
            q,ord=p[1:3]
            if q not in self.ambiguous and (q not in self.decls or not 0<=ord<self.decls[q]):
                add("bad-head-constructor",loc)
            return pat_vars(p[3][0],loc) if p[3] else []
        for d,decln in self.defs.items():
            sites=decln["sites"]
            counts={}
            def walk(s,scope,stk=()):
                if s not in sites or s in stk:
                    raise BadDocument("unresolved or cyclic site")
                counts[s]=counts.get(s,0)+1
                n=sites[s]
                op=n[0]
                if op=="local" and n[1] not in scope:
                    raise BadDocument("unresolved local")
                if op=="literal":
                    roots.append((["literal",d,s],n[1]))
                if op=="let":
                    walk(n[1],scope,stk+(s,))
                    walk(n[2],scope|{d+"."+s},stk+(s,))
                elif op=="case_of":
                    walk(n[1],scope,stk+(s,))
                    for i,(_,b) in enumerate(n[3]):
                        walk(b,scope|{d+"."+s+".b"+str(i)},stk+(s,))
                    if n[4] is not None:
                        walk(n[4],scope,stk+(s,))
                else:
                    for b in body_sites(n):
                        walk(b,scope,stk+(s,))
            if "root" in decln:
                walk(decln["root"],{d+"."+p for p in decln["parameters"]})
            else:
                if not decln["rules"]:
                    add("no-rules",["definition",d])
                for i,row in enumerate(decln["rules"]):
                    where=["head",d,i]
                    if len(row["patterns"])!=len(decln["parameters"]):
                        add("rule-arity",where)
                    names=[v for pp in row["patterns"] for v in pat_vars(pp,where)]
                    if len(set(names))!=len(names):
                        add("repeated-head-variable",where)
                    walk(row["body"],{f"{d}.r{i}.{p}" for p in names})
            if any(counts.get(s)!=1 for s in sites):
                raise BadDocument("not one rooted path per written site")
            for s,n in sites.items():
                if n[0]=="call":
                    target,children,members=n[1:4]
                    if target not in self.defs or len(children)==0 or len(children)!=len(self.defs[target]["parameters"]):
                        raise BadDocument("written call arity or target")
                    for p,t in sorted(members.items(),key=lambda kv:int(kv[0])):
                        at=int(p)
                        if str(at)!=p or not 0<=at<len(children):
                            raise BadDocument("member position outside call")
                        if t is None:
                            add("missing-membership-test",["call",d,s,at+1])
                        else:
                            if t not in self.defs or len(self.defs[t]["parameters"])!=1:
                                raise BadDocument("membership test arity or target")
                            test_defs.add(t)
                            guards.append({"call":[d,s],"position":at+1,"test":t,"rule":"T1"})
                    for t in self.defs[target].get("conditions",[]):
                        name=t["test"]
                        if name not in self.defs or len(t["on"]) not in (1,2) or len(t["on"])!=len(self.defs[name]["parameters"]) or not all(0<=p<len(children) for p in t["on"]):
                            raise BadDocument("condition test position, arity or target")
                        test_defs.add(name)
                elif n[0]=="case":
                    if n[1] not in self.ambiguous and (n[1] not in self.decls or not 0<=n[2]<self.decls[n[1]]):
                        add("bad-written-case",["constructor",d,s])
                elif n[0]=="case_of":
                    q=n[2]; bs=[i for i,_ in n[3]]
                    if q not in self.ambiguous:
                        if q not in self.decls or any(not 0<=i<self.decls[q] for i in bs):
                            add("bad-analysis-choice",["analysis",d,s])
                        elif n[4] is None and len(set(bs))!=self.decls[q]:
                            add("incomplete-analysis",["analysis",d,s])
                    if len(set(bs))!=len(bs):
                        add("repeated-branch",["analysis",d,s])
            rc=decln.get("result_check")
            if rc is not None and (rc not in self.x["result_maps"] or set(self.x["result_maps"][rc])!=set(self.cat) or not all(v in ("accepted","rejected","exhausted") for v in self.x["result_maps"][rc].values())):
                raise BadDocument("not a complete supplied result map")
        for t in sorted(test_defs):
            if self.defs[t].get("conditions",[]):
                raise BadDocument("conditions on an implicit test definition")
        for where,ref in roots:
            root_check(self.catalogue(ref),where)
        if self.observer=="linked-exact":
            d,s,v=self.selected
            if type(v) is not int or v<1:
                add("bad-selected-visit",["export",self.ctx["export"]])
            if self.selection_class(d,s)=="structural":
                add("selected-structural-site",["export",self.ctx["export"]])
            if self.selection_class(d,s)=="missing":
                add("unknown-selected-site",["export",self.ctx["export"]])
        results=[{"def":d,"role":"result","when":"after-body-before-use","possible":["rejected","exhausted"]} for d,item in self.defs.items() if item.get("result_check") is not None]
        self.manifest={"inserted_guards":guards,"possible_guard_failure":bool(guards or any(item.get("conditions") for item in self.defs.values())),"results":results}
        return reasons

    def selection_class(self,d,s):
        if d not in self.defs:
            return "missing"
        if s=="entry" and d==self.entry:
            return "priced"
        nodes=self.defs[d]["sites"]
        if s in nodes:
            return "structural" if nodes[s][0] in ("let","case_of") else "priced"
        m=re.fullmatch(r"([^.]+)\.(membership|condition)\(([0-9]+)\)",s)
        if m and m[1] in nodes and nodes[m[1]][0]=="call":
            n=nodes[m[1]]
            role=m[2]; i=int(m[3])
            if role=="membership" and i>=1 and n[3].get(str(i-1)) is not None:
                return "priced"
            if role=="condition" and 1<=i<=len(self.defs[n[1]].get("conditions",())):
                return "priced"
        # Paper-only spelling for prospective result-check selection controls.
        if s.endswith(".result") and s[:-7] in nodes and nodes[s[:-7]][0]=="call" and self.defs[nodes[s[:-7]][1]].get("result_check") is not None:
            return "structural"
        return "missing"

    def balances(self):
        return [self.current["W"],self.current["C"]]

    def sample_commit(self,d,s,visit,w,c,after):
        if (d,s,visit)==self.selected:
            self.sample={"debit":[w,c],"available":after}

    def event(self,d,s,visit,act,kind,w,c,stage=None,quote=None):
        if len(self.events)>=MAX_EVENTS:
            raise Outside("logical attempt ceiling")
        before=self.balances()
        deficit=[max(0,w-before[0]),max(0,c-before[1])]
        axis="work" if deficit[0] else ("construction" if deficit[1] else None)
        phases=["Quote","PairCheck" if kind in ("tuple","case") else "WorkCheck"]
        row={"kind":kind,"key":[d,s,visit],"activation":act,"before":before,"request":[w,c],"prefix":len(self.paid),"quote":quote,"phases":phases}
        self.events.append(row)
        self.record("event",index=len(self.events)-1)
        if axis is not None:
            row.update(terminal=phases[-1],axis=axis,deficit=deficit,after=before,committed=False,hold=[0,0])
            raise End({"stop":axis},{"key":[d,s,visit],"activation":act,"phase":phases[-1]},"cut")
        phases.extend(["Hold","Stage","Commit"])
        row["stage"]=stage() if callable(stage) else stage
        self.current["W"]-=w
        self.current["C"]-=c
        after=self.balances()
        q=len(self.paid)+1
        self.paid.append({"index":q,"key":[d,s,visit],"activation":act,"debit":[w,c]})
        row.update(terminal="Commit",after=after,committed=True,hold=[w,c],debit=[w,c],ordinal=q)
        self.sample_commit(d,s,visit,w,c,after)
        return q,row["stage"]

    def price_leaf(self,d,s,visit,act,kind,ref,val,binder=None):
        q,_=self.event(d,s,visit,act,kind,1,0,{"ref":ref,"binder":binder})
        return Value(val,ref,q,{"event":[d,s,visit],"activation":act})

    def getpool(self,p):
        return Value(self.cat[p],p,None,{"admitted":p})

    def materialize(self,v):
        r=self.index.get(v)
        fresh=r is None
        if fresh:
            r="formed:"+str(self.next_ref)
            self.next_ref+=1
            self.index[v]=r
        return r,fresh

    def failure(self,kind,f,args,loc,tag=None):
        p={"definition":f,"args":[content(x.val) for x in args],"held":[],"kind":kind}
        if tag is not None:
            p["check"]=tag
        raise End({"failure":p},loc,"failure")

    def eval(self,d,s,env,a,depth):
        if depth>MAX_DEPTH:
            raise Outside("logical activation depth ceiling")
        self.peak=max(self.peak,depth)
        node=self.defs[d]["sites"][s]
        k=node[0]
        v=self.visit(d,s)
        origin={"event":[d,s,v],"activation":a}
        if k=="literal":
            x=self.getpool(node[1])
            return self.price_leaf(d,s,v,a,"literal",x.ref,x.val,node[1])
        if k=="local":
            x=env[node[1]]
            return self.price_leaf(d,s,v,a,"local",x.ref,x.val,node[1])
        if k=="let":
            x=self.eval(d,node[1],env,a,depth)
            self.record("let",key=[d,s,v],activation=a,bind=x.obj(),prefix=len(self.paid))
            return self.eval(d,node[2],{**env,d+"."+s:x},a,depth)
        if k in ("tuple","case"):
            parts=[]
            fields=node[1] if k=="tuple" else [node[3]]
            for i,field in enumerate(fields):
                try:
                    parts.append(self.eval(d,field,env,a,depth))
                except End:
                    self.record("recoverable-pending",key=[d,s,v],activation=a,position=i+1,prior=[x.obj() for x in parts])
                    raise
            if k=="tuple":
                body=("tuple",tuple(x.val for x in parts))
                w=sum(qarg(x.val) for x in parts)+len(parts)+1
                c=len(parts)+1
            else:
                body=("case",node[1],self.decls[node[1]],node[2],parts[0].val)
                w=qarg(parts[0].val)+2
                c=2
            def stage():
                r,fresh=self.materialize(body)
                return {"ref":r,"fresh":fresh,"slots":[x.ref for x in parts]}
            q,st=self.event(d,s,v,a,k,w,c,stage,[x.obj() for x in parts])
            return Value(body,st["ref"],q,origin)
        if k=="case_of":
            x=self.eval(d,node[1],env,a,depth)
            if not con(x.val) or x.val[1:3]!=(node[2],self.decls[node[2]]):
                self.record("branch",key=[d,s,v],activation=a,chosen="none")
                return Value(NONE,self.index[NONE],None,{"structural-none":[d,s,v]})
            for i,(ordinal,body) in enumerate(node[3]):
                if ordinal==x.val[3]:
                    z=Value(x.val[4],self.index[x.val[4]],x.witness,x.producer)
                    self.record("branch",key=[d,s,v],activation=a,chosen=i,bound=z.obj())
                    return self.eval(d,body,{**env,f"{d}.{s}.b{i}":z},a,depth)
            self.record("branch",key=[d,s,v],activation=a,chosen="else")
            return self.eval(d,node[4],env,a,depth)
        if k=="call":
            return self.call(d,s,v,a,env,depth,node)
        raise Outside("unmodeled execution form")

    def call(self,d,s,v,a,env,depth,node):
        target,children,members=node[1:4]
        args=[]
        for i,child in enumerate(children):
            try:
                args.append(self.eval(d,child,env,a,depth))
            except End:
                self.record("recoverable-pending",key=[d,s,v],activation=a,position=i+1,prior=[x.obj() for x in args])
                raise
        cond=self.defs[target].get("conditions",[])
        plan_m=[("membership",int(i)+1,t,[int(i)]) for i,t in sorted(members.items(),key=lambda kv:int(kv[0]))]
        plan_c=[("condition",i+1,x["test"],x["on"]) for i,x in enumerate(cond)]
        self.record("ready",key=[d,s,v],activation=a,target=target,args=[x.obj() for x in args],pair=self.balances(),plan=plan_m+plan_c)
        for typ,index,definition,positions in plan_m+plan_c:
            passed=self.test(d,s,v,a,depth,target,typ,index,definition,[args[i] for i in positions])
            if not passed:
                self.failure("guard",target,args,{"key":[d,s,v],"activation":a},[typ,index])
        witness=[x.witness for x in args]
        if any(p is None or not 1<=p<=len(self.paid) or p in self.used for p in witness) or len(set(witness))!=len(witness):
            raise Outside("unbound ordinary-call supplying witness")
        self.used.update(witness)
        uid=None
        def stage():
            nonlocal uid
            uid=self.allocate()
            return {"callee_activation":uid,"bindings":[x.ref for x in args]}
        try:
            q,_=self.event(d,s,v,a,"call",1,0,stage,{"target":target,"args":[x.obj() for x in args],"witness":witness})
        except End:
            self.record("dispatch",key=[d,s,v],state="unreached",target=target)
            raise
        result=self.dispatch(target,args,uid,depth+1,[d,s,v])
        result=self.result(target,result,[d,s,v],uid,("written",d,s,v))
        return Value(result.val,result.ref,q,{"event":[d,s,v],"activation":a,"body":result.obj()})

    def test(self,d,s,trigger,a,depth,target,typ,index,definition,args):
        label=f"{s}.{typ}({index})"
        v=self.visit(d,label)
        base={"key":[d,label,v],"trigger":[d,s,trigger],"role":[typ,index],"name":definition,"reused":[x.obj() for x in args]}
        uid=None
        def stage():
            nonlocal uid
            uid=self.allocate()
            return {"callee_activation":uid,"bindings":[x.ref for x in args]}
        try:
            self.event(d,label,v,a,"test",1,0,stage,base)
        except End as e:
            self.record("test-settlement",**base,state="unpaid-test",stop=e.loc)
            raise
        try:
            x=self.dispatch(definition,args,uid,depth+1,[d,label,v])
        except End as e:
            label_state="test-failure" if e.role=="failure" else "body-cut"
            self.record("test-settlement",**base,state=label_state,stop=e.loc,terminal=e.public,callee_activation=uid)
            raise
        try:
            x=self.result(definition,x,[d,label,v],uid,("implicit",d,label,v))
        except End as e:
            label_state="test-failure" if e.role=="failure" else ("result-check-exhausted" if e.role=="result" else "body-cut")
            self.record("test-settlement",**base,state=label_state,stop=e.loc,terminal=e.public,callee_activation=uid)
            raise
        if x.val==TRUE:
            accepted=True
        elif x.val==FALSE:
            accepted=False
        else:
            self.void_prefix=True
            self.record("malformed-test-verdict",**base,returned=x.obj())
            raise BadDocument("test returned a non-verdict; void paid prefix")
        self.record("test-settlement",**base,state="accept" if accepted else "reject",returned=x.obj(),callee_activation=uid)
        return accepted

    def pattern(self,p,x,trace,slot):
        if p[0]=="var":
            trace.append({"path":slot,"kind":"variable","ref":x.ref})
            return {p[1]:x}
        q,ordinal,sub=p[1:4]
        trace.append({"path":slot,"kind":"tag","expected":[q,self.decls[q],ordinal],"ref":x.ref})
        if not con(x.val) or x.val[1:4]!=(q,self.decls[q],ordinal):
            return None
        value=x.val[4]
        ref=self.index[value]
        trace.append({"path":slot,"kind":"payload","ref":ref})
        y=Value(value,ref,x.witness,x.producer)
        if not sub:
            return {} if value==EMPTY else None
        return self.pattern(sub[0],y,trace,slot+[1])

    def dispatch(self,target,args,uid,depth,callkey):
        if depth>MAX_DEPTH:
            raise Outside("logical activation depth ceiling")
        self.peak=max(self.peak,depth)
        node=self.defs[target]
        if "root" in node:
            env={target+"."+p:x for p,x in zip(node["parameters"],args)}
            return self.eval(target,node["root"],env,uid,depth)
        rejected=[]
        for i,row in enumerate(node["rules"]):
            trace=[]
            temp={}
            lost=None
            for pos,(pat,arg) in enumerate(zip(row["patterns"],args),1):
                binds=self.pattern(pat,arg,trace,[pos])
                if binds is None:
                    lost=pos
                    break
                temp.update(binds)
            if lost is not None:
                rejected.append({"rule":i,"position":lost,"discarded":{k:v.obj() for k,v in temp.items()},"reads":trace})
                continue
            self.record("match",key=callkey,callee_activation=uid,definition=target,rule=i,substitution={k:v.obj() for k,v in temp.items()},rejected=rejected,reads=trace)
            env={f"{target}.r{i}.{p}":x for p,x in temp.items()}
            return self.eval(target,row["body"],env,uid,depth)
        self.record("unmatched",key=callkey,callee_activation=uid,definition=target,rejected=rejected,args=[x.obj() for x in args])
        self.failure("unmatched",target,args,{"key":callkey,"activation":uid})

    def result(self,target,out,callkey,uid,site_role):
        check=self.defs[target].get("result_check")
        if check is None:
            return out
        if out.ref not in self.x["result_maps"][check]:
            raise Outside("no supplied result record for obtained reference")
        disposition=self.x["result_maps"][check][out.ref]
        self.record("result-check",key=callkey,activation=uid,definition=target,map=check,obtained=out.obj(),disposition=disposition,pair=self.balances())
        if disposition=="accepted":
            return out
        if disposition=="rejected":
            self.failure("result",target,[out],{"key":callkey,"activation":uid},"result")
        raise End({"stop":"result-check-allowance"},{"key":callkey,"activation":uid,"map":check,"invocation":site_role},"result")

    def run(self):
        try:
            reasons=self.grounds()
        except BadDocument as e:
            return {"class":"document-error","public":{"tool":str(e)},"private":None}
        except Outside as e:
            return {"class":"NOT RUN","public":None,"private":{"reason":str(e)}}
        if reasons:
            if len(reasons)==1:
                return {"class":"pre-entry","public":{"report":reasons[0]},"private":None}
            return {"class":"multiple-grounds","public":{"tool":"multiple grounds","count":len(reasons)},"private":{"grounds":reasons}}
        loc=None
        try:
            handle=self.x["offered"][0]
            got=self.getpool(self.x["admissions"][handle])
            unit=self.allocate()
            d=self.entry
            x=self.price_leaf(d,"entry",self.visit(d,"entry"),unit,"entry",got.ref,got.val,self.defs[d]["parameters"][0])
            r=self.eval(d,self.defs[d]["root"],{d+"."+self.defs[d]["parameters"][0]:x},unit,1)
            public={"result":content(r.val)}
            outclass="return"
        except Outside as e:
            return {"class":"NOT RUN","public":None,"private":{"reason":str(e),"paid":len(self.paid),"peak_depth":self.peak}}
        except BadDocument as e:
            return {"class":"document-error","public":{"tool":str(e)},"private":{"void_prefix":self.void_prefix,"events":self.events,"structure":self.rec}}
        except End as e:
            public=e.public;loc=e.loc
            outclass="failure" if "failure" in public else "stop"
        sample=self.sample if self.sample is not None else {"debit":[0,0],"available":self.balances()}
        purchased=dict(public)
        if self.observer=="linked-exact":
            purchased["selected"]=sample
        body={"pair":self.balances(),"events":self.events,"paid":self.paid,"structure":self.rec,"manifest":self.manifest,"terminal":loc,"activations":self.activation,"peak_depth":self.peak}
        return {"class":outclass,"public":purchased,"private":body}

def freeze_predictions(source,output):
    starts=json.loads(Path(source).read_text())
    data=[]
    for doc in starts:
        for ob in ("ordinary","linked-exact"):
            data.append({"start":doc["start"],"program":doc["context"]["program"],"observer":ob,**Model(doc,ob).run()})
    Path(output).write_text(json.dumps(data,separators=(",",":"),ensure_ascii=False)+"\n")
    from collections import Counter
    print("starts",len(starts),"purchases",len(data),"classes",dict(Counter((x["observer"],x["class"]) for x in data)))
    for ob in ("ordinary","linked-exact"):
        print(ob,"paid",sum(len(k.get("paid",[])) for x in data if x["observer"]==ob and (k:=x["private"])))
if __name__=="__main__":
    freeze_predictions(sys.argv[1],sys.argv[2])
