"""Desk relation evaluated recursively; content/origin-level records only."""
class End(Exception):
    def __init__(self, outcome): self.outcome=outcome
def run(defs, inp, grant, selected, hook=None):
    W,C=grant
    trace=[]; visits={}; act=0; paid=0; used=set(); sample=None; subjects=[]
    none=("case","option",0,("tuple",()))
    def nextact():
        nonlocal act
        act+=1
        return act
    def visit(site):
        v=visits.get(site,0)+1; visits[site]=v; return v
    def event(site,a,q,detail=(),assignment=(),ruled=False):
        nonlocal W,C,paid,sample
        v=visit(site)
        def interrupted(phase):
            if hook==(site,v,phase):
                trace.append(("host",site,v,a,phase,q if phase=="hold" else (0,0),paid,(W,C)))
                raise End(("host",site,v,phase))
        interrupted("before")
        if assignment:
            assert len(set(assignment))==len(assignment) and not used.intersection(assignment)
            assert all(0<x<=paid for x in assignment)
            used.update(assignment)
        trace.append(("quote",site,v,a,q,(W,C),detail,assignment))
        dw=max(0,q[0]-W); dc=max(0,q[1]-C)
        if dw or dc:
            trace.append(("cut",site,v,a,(dw,dc),"W" if dw else "C"))
            if ruled: trace.append(("unreached",site,v,a))
            raise End(("cut","W" if dw else "C",site,v))
        interrupted("hold")
        W-=q[0]; C-=q[1]; paid+=1
        trace.append(("commit",site,v,a,paid,q,(W,C)))
        if selected==(site,v): sample=(q,(W,C))
        interrupted("commit")
        return paid,v
    def h(v): return max(1,v.bit_length()) if type(v) is int else 1
    def patmatch(p,val,path,sub,reads):
        tags,var=p
        if not tags:
            if var is None:
                reads.append(("empty",path,val==("tuple",())))
                return val==("tuple",())
            sub[var]=val; return True
        good=isinstance(val,tuple) and val[:3]==("case",*tags[0])
        reads.append(("tag",path,tags[0],good))
        if not good: return False
        reads.append(("payload",path))
        return patmatch((tags[1:],var),val[3],path+1,sub,reads)
    def callee(f,args,a,callsite,cv):
        params,root,heads=defs[f]
        if root is not None: return evaluate(root,dict(zip(params,args)),a,f,True)
        for i,(head,body) in enumerate(heads):
            sub={}; inspected=[]
            for j,(p,x) in enumerate(zip(head,args),1):
                rd=[]; ok=patmatch(p,x,0,sub,rd); inspected.append((j,tuple(rd),ok))
                if not ok:
                    trace.append(("head",f,a,i,tuple(inspected),"miss",tuple(sub.items())))
                    break
            else:
                trace.append(("head",f,a,i,tuple(inspected),"hit",tuple(sub.items())))
                return evaluate(body,sub,a,f,True)
        raise End(("failure",f,callsite,cv,args,()))
    def evaluate(e,env,a,f,tail=False):
        site,t,*s=e
        if t=="lit":
            o,_=event(site,a,(1,0),("literal",s[0])); return s[0],o
        if t=="local":
            val=env[s[0]]; o,_=event(site,a,(1,0),("local",s[0],val)); return val,o
        if t=="let":
            k,x,b=s; v,o=evaluate(x,env,a,f)
            trace.append(("let",site,a,k,v,o)); return evaluate(b,{**env,k:v},a,f,tail)
        if t=="analysis":
            x,c,arms,els=s; visitno=visit(site); subjects.append((site,visitno,a))
            trace.append(("enter",site,visitno,a)); v,o=evaluate(x,env,a,f)
            subjects.pop()
            if isinstance(v,tuple) and v[:2]==("case",c):
                for i,(j,k,b) in enumerate(arms):
                    if j==v[2]:
                        trace.append(("select",site,visitno,a,i,v,o,k,v[3]))
                        return evaluate(b,{**env,k:v[3]},a,f,tail)
                trace.append(("select",site,visitno,a,"else",v,o)); return evaluate(els,env,a,f,tail)
            trace.append(("select",site,visitno,a,"outside",v,o))
            return none,o
        if t=="tuple" or t=="case":
            exprs=s[0] if t=="tuple" else (s[2],)
            positions=tuple(evaluate(x,env,a,f) for x in exprs)
            vals=tuple(v for v,_ in positions)
            if t=="tuple": v=("tuple",vals); q=(sum(map(h,vals))+len(vals)+1,len(vals)+1)
            else: v=("case",s[0],s[1],vals[0]); q=(h(vals[0])+2,2)
            o,_=event(site,a,q,(t,positions,v)); return v,o
        target,xs,guards=s
        args=tuple(evaluate(x,env,a,f) for x in xs)
        vs=tuple(v for v,_ in args); os=tuple(o for _,o in args)
        for check,test,order in guards:
            argv=tuple(vs[i] for i in order); ts=site+"#"+check
            _,tv=event(ts,a,(1,0),("test",test,argv),ruled=bool(defs[test][2]))
            na=nextact(); trace.append(("transfer",ts,a,na,test,argv,False))
            truth,_=callee(test,argv,na,ts,tv)
            trace.append(("guard",site,check,truth))
            if truth==("case","truth",0,("tuple",())): raise End(("guard-failure",target,check,vs,()))
            assert truth==("case","truth",1,("tuple",()))
        co,cv=event(site,a,(1,0),("call",target,args),os,ruled=bool(defs[target][2]))
        na=nextact()
        trace.append(("transfer",site,a,na,target,vs,tail and target==f))
        v,_=callee(target,vs,na,site,cv)
        return v,co
    try:
        event("root.entry",0,(1,0),("input",inp))
        v,o=callee("root",(inp,),nextact(),"root.entry",1)
        result=("return",v)
    except End as end:
        result=end.outcome
        if result[0] in ("cut","host"):
            trace.extend(("subject-cut",*p) for p in reversed(subjects))
    if sample is None: sample=((0,0),(W,C))
    return result,(W,C),paid,tuple(trace),sample
