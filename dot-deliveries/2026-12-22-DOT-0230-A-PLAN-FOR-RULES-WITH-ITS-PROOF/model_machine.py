"""Independent abstract continuation interpreter; no actual cells or tickets."""
def run(defs, inp, grant, selected, hook=None):
    budget=list(grant); rec=[]; hits={}; serial=0; activated=0; assignments={}; observed=None
    open_subjects=[]; continuation=[]; terminal=None; current=None; returned=None
    none=("case","option",0,("tuple",()))
    class Halt(Exception): pass
    def next_visit(s):
        n=1+hits.get(s,0); hits[s]=n; return n
    def pay(s,alpha,w,c,details,origins=(),rules=False):
        nonlocal serial,observed,terminal
        n=next_visit(s); q=(w,c); before=tuple(budget)
        if hook==(s,n,"before"):
            terminal=("host",s,n,"before"); rec.append(("host",s,n,alpha,"before",(0,0),serial,before)); raise Halt
        for index,origin in enumerate(origins,1):
            assert 0<origin<=serial and origin not in assignments
            assignments[origin]=(s,n,index)
        rec.append(("quote",s,n,alpha,q,before,details,origins))
        misses=tuple(max(x-y,0) for x,y in zip(q,before))
        if any(misses):
            ax="C" if not misses[0] else "W"
            terminal=("cut",ax,s,n)
            rec.append(("cut",s,n,alpha,misses,ax))
            if rules: rec.append(("unreached",s,n,alpha))
            raise Halt
        if hook==(s,n,"hold"):
            terminal=("host",s,n,"hold"); rec.append(("host",s,n,alpha,"hold",q,serial,before)); raise Halt
        budget[0]=before[0]-w; budget[1]=before[1]-c; serial+=1
        after=tuple(budget); rec.append(("commit",s,n,alpha,serial,q,after))
        if (s,n)==selected: observed=(q,after)
        if hook==(s,n,"commit"):
            terminal=("host",s,n,"commit"); rec.append(("host",s,n,alpha,"commit",(0,0),serial,after)); raise Halt
        return serial,n
    def choose(f,vals,alpha,locus,callvisit):
        nonlocal terminal
        names,plain,heads=defs[f]
        if plain is not None: return (plain,dict(zip(names,vals)),alpha,f,True)
        for idx,(head,body) in enumerate(heads):
            binds=[]; outcomes=[]
            for position in range(len(vals)):
                chain,var=head[position]; x=vals[position]; reads=[]; fits=True
                depth=0
                for name,num in chain:
                    match=type(x)==tuple and len(x)==4 and x[0]=="case" and x[1]==name and x[2]==num
                    reads.append(("tag",depth,(name,num),match))
                    if not match: fits=False; break
                    reads.append(("payload",depth)); x=x[3]; depth+=1
                if fits:
                    if var is None:
                        fits=x==("tuple",()); reads.append(("empty",depth,fits))
                    else: binds.append((var,x))
                outcomes.append((position+1,tuple(reads),fits))
                if not fits: break
            complete=all(y[2] for y in outcomes) and len(outcomes)==len(vals)
            rec.append(("head",f,alpha,idx,tuple(outcomes),"hit" if complete else "miss",tuple(binds)))
            if complete: return (body,dict(binds),alpha,f,True)
        terminal=("failure",f,locus,callvisit,vals,()); raise Halt
    def transfer(site,a,target,vs,tail,cv):
        nonlocal activated
        activated+=1; rec.append(("transfer",site,a,activated,target,vs,tail))
        return choose(target,vs,activated,site,cv)
    def width(x):
        return (x.bit_length() or 1) if isinstance(x,int) else 1
    def ready(e,env,a,f,tail,positions,index=0):
        nonlocal current,returned
        site,t,*p=e
        values=tuple(item[0] for item in positions)
        if t=="tuple":
            value=("tuple",values); m=len(values)
            origin,_=pay(site,a,1+m+sum(width(x) for x in values),1+m,("tuple",positions,value))
            returned=(value,origin); return
        if t=="case":
            value=("case",p[0],p[1],values[0])
            origin,_=pay(site,a,width(values[0])+2,2,("case",positions,value))
            returned=(value,origin); return
        target,children,guards=p
        if index<len(guards):
            check,test,order=guards[index]; ts=site+"#"+check
            refs=tuple(values[j] for j in order)
            _,visit=pay(ts,a,1,0,("test",test,refs),rules=bool(defs[test][2]))
            continuation.append(("test-return",e,env,a,f,tail,positions,index))
            current=transfer(ts,a,test,refs,False,visit); return
        origin,visit=pay(site,a,1,0,("call",target,positions),tuple(x[1] for x in positions),rules=bool(defs[target][2]))
        replacing=tail and target==f
        # Tail calls in a callee preserve the existing creator continuation; at root
        # there is no origin observer beyond the top return content.
        if not replacing: continuation.append(("call-return",origin))
        current=transfer(site,a,target,values,replacing,visit)
    try:
        pay("root.entry",0,1,0,("input",inp)); activated=1
        current=choose("root",(inp,),activated,"root.entry",1)
        while True:
            if current is not None:
                e,env,a,f,tail=current; current=None; site,t,*p=e
                if t in ("lit","local"):
                    if t=="lit": v=p[0]; detail=("literal",v)
                    else: v=env[p[0]]; detail=("local",p[0],v)
                    o,_=pay(site,a,1,0,detail); returned=(v,o)
                elif t=="let":
                    continuation.append(("let",e,env,a,f,tail))
                    current=(p[1],env,a,f,False)
                elif t=="analysis":
                    visit=next_visit(site); open_subjects.append((site,visit,a)); rec.append(("enter",site,visit,a))
                    continuation.append(("analysis",e,env,a,f,tail,visit))
                    current=(p[0],env,a,f,False)
                else:
                    kids=p[0] if t=="tuple" else (p[2],) if t=="case" else p[1]
                    if kids:
                        continuation.append(("args",e,env,a,f,tail,kids,0,()))
                        current=(kids[0],env,a,f,False)
                    else: ready(e,env,a,f,tail,())
                continue
            assert returned is not None
            v,o=returned; returned=None
            if not continuation:
                terminal=("return",v); break
            task=continuation.pop(); mode=task[0]
            if mode=="call-return":
                returned=(v,task[1]); continue
            e,env,a,f,tail=task[1:6]; site,t,*p=e
            if mode=="let":
                rec.append(("let",site,a,p[0],v,o))
                current=(p[2],dict(env)|{p[0]:v},a,f,tail)
            elif mode=="analysis":
                visit=task[6]; assert open_subjects.pop()==(site,visit,a)
                if type(v)==tuple and v[:2]==("case",p[1]):
                    found=next(((i,k,b) for i,(j,k,b) in enumerate(p[2]) if j==v[2]),None)
                    if found is None:
                        rec.append(("select",site,visit,a,"else",v,o)); current=(p[3],env,a,f,tail)
                    else:
                        i,k,b=found
                        rec.append(("select",site,visit,a,i,v,o,k,v[3])); current=(b,dict(env)|{k:v[3]},a,f,tail)
                else:
                    rec.append(("select",site,visit,a,"outside",v,o)); returned=(none,o)
            elif mode=="args":
                kids,j,earlier=task[6:]; data=(*earlier,(v,o)); j+=1
                if j<len(kids):
                    continuation.append(("args",e,env,a,f,tail,kids,j,data))
                    current=(kids[j],env,a,f,False)
                else: ready(e,env,a,f,tail,data)
            elif mode=="test-return":
                positions,index=task[6:]; check=p[2][index][0]
                rec.append(("guard",site,check,v))
                if v==("case","truth",0,("tuple",())):
                    terminal=("guard-failure",p[0],check,tuple(x[0] for x in positions),()); raise Halt
                assert v==("case","truth",1,("tuple",()))
                ready(e,env,a,f,tail,positions,index+1)
            else: raise AssertionError(mode)
    except Halt:
        if terminal[0] in ("cut","host"):
            rec.extend(("subject-cut",*x) for x in open_subjects[::-1])
    after=tuple(budget)
    return terminal,after,serial,tuple(rec),observed if observed is not None else ((0,0),after)
