"""Source-only B14 desk model. No Loom code, installed reader or capture decoder."""
import collections
import json
from pathlib import Path
import sys

MAX_REACH = 512
MAX_FRAMES = 64
MAX_ROOT = 4096  # model guard, not the tool's 100000 boundary
BUILTINS = {"option": 2, "order": 3, "truth": 2}
EMPTY = ("tuple", ())
NONE = ("case", "option", 2, 0, EMPTY)
PAID = {"local", "literal", "call", "tuple", "case"}
SHAPES = {"local": 2, "literal": 2, "call": 3, "let": 3, "tuple": 2, "case": 4}

class Document(Exception):
    pass

class Outside(Exception):
    pass

class Capped(Exception):
    pass

class Stop(Exception):
    def __init__(self, event):
        self.event = event

class Failed(Exception):
    def __init__(self, definition, positions):
        self.definition, self.positions = definition, positions

def natural(x):
    return type(x) is int and x >= 0

def require(p, reason):
    if not p:
        raise Document(reason)

def show(content):
    if natural(content):
        return content
    if content[0] == "tuple":
        return {"tuple": [show(x) for x in content[1]]}
    return {"case": [content[1],content[3],show(content[4])]}

def desc(content):
    if natural(content):
        return ["natural"]
    if content[0]=="tuple":
        return ["tuple",len(content[1])]
    return list(content[:4])

def width(content):
    if natural(content):
        return max(1,content.bit_length())
    if content[0] == "tuple" or content == NONE:
        return 1
    raise Outside("ordinary case has no B4 contribution")

def setup(s, observer):
    """Return fixed grounds and the statically resolved document. No event can run here."""
    require(s.get("batch") in ("B14","B14-PROPOSED"),"batch outside model")
    if s.get("admission_mode")!="program-choice-roots" or s.get("rule_mode")!="guard-free-first-match":
        raise Outside("not B14 guard-free program-choice trial")
    ctx=s["context"]
    if ctx["schedule"]!="no-external-interruption" or ctx["scope"]!="serial-root" or ctx["export"]!="b":
        raise Outside("not the no-interruption serial export")
    prog=s["program"]
    ds, top=prog["definitions"],prog["entry"]
    require(top in ds and "root" in ds[top] and len(ds[top]["parameters"])==1,"plain unary entry")
    pool=s["pool"]
    offered=s["offered"]
    require(len(offered)==1,"one offered handle")
    adm=s["admissions"]
    require(all(v in pool for v in adm.values()),"admission-map reference")
    decl=s["declarations"]
    decl=list(decl.items()) if isinstance(decl,dict) else decl
    choices=dict(BUILTINS)
    dubious=set()
    grounds=[]
    def fault(kind,cause,locus):
        grounds.append({"kind":kind,"cause":cause,"locus":locus})
    def namestr(n):
        return isinstance(n,str) and n and "." not in n
    for i,(n,k) in enumerate(decl):
        require(namestr(n) and natural(k),"choice syntax")
        if n in choices:
            fault("admission","duplicate-declaration",["declaration",i,n])
            dubious.add(n)
        else:
            choices[n]=k
    resolved={}
    def val(label,active=()):
        require(label in pool,"pool reference")
        require(label not in active,"cyclic catalogue")
        if label in resolved:
            return resolved[label]
        raw=pool[label]
        if natural(raw):
            ans=raw
        elif isinstance(raw,list) and len(raw)==2 and raw[0]=="tuple" and isinstance(raw[1],list):
            ans=("tuple",tuple(val(x,active+(label,)) for x in raw[1]))
        elif isinstance(raw,list) and len(raw)==5 and raw[0]=="case" and namestr(raw[1]) and natural(raw[2]) and natural(raw[3]):
            ans=("case",raw[1],raw[2],raw[3],val(raw[4],active+(label,)))
        else:
            raise Document("catalogue node")
        resolved[label]=ans
        return ans
    for label in pool:
        val(label)
    require(len(set(resolved.values()))==len(pool),"catalogue content not unique")
    if ctx["descriptors"]["profile"]!="b4-pair":
        fault("configuration","unknown-profile",["export",ctx["export"],"profile"])
    grant=s["grant"]
    require(all(k in ("W","C") and natural(v) for k,v in grant.items()),"grant syntax")
    for k in ("W","C"):
        if k not in grant:
            fault("configuration","missing-grant",["export",ctx["export"],k])
    if offered[0] not in adm:
        fault("admission","unadmitted-handle",["handle",ctx["admission_map"],offered[0]])
    roots=[adm[offered[0]]] if offered[0] in adm else []
    patterns={}
    def check_pat(p,loc,seen):
        require(isinstance(p,list) and bool(p),"pattern syntax")
        if p[0]=="var":
            require(len(p)==2 and namestr(p[1]),"variable pattern")
            if p[1] in seen:
                fault("admission","duplicate-head-variable",loc)
            seen.add(p[1])
        else:
            require(p[0]=="con" and len(p)==4 and namestr(p[1]) and natural(p[2]) and isinstance(p[3],list) and len(p[3])<=1,"constructor-pattern syntax")
            q,n=p[1:3]
            if q not in choices:
                fault("admission","undeclared-pattern-choice",loc)
            elif q not in dubious and n>=choices[q]:
                fault("admission","pattern-ordinal-out-of-range",loc)
            for inner in p[3]:
                check_pat(inner,loc,seen)
    for d,dv in ds.items():
        sites=dv["sites"]
        ps=dv["parameters"]
        require(namestr(d) and all(namestr(p) for p in ps) and len(set(ps))==len(ps),"definition or parameter identity")
        require(all(namestr(n) and n not in ps for n in sites),"site identity")
        require(("rules" in dv)!=("root" in dv),"definition route")
        if "rules" in dv:
            rs=dv["rules"]
            if not rs:
                fault("admission","empty-rule-list",["definition",d])
            for i,rule in enumerate(rs):
                loc=["rule-head",d,i]
                if len(rule["patterns"]) != len(ps):
                    fault("admission","head-arity",loc)
                seen=set()
                for p in rule["patterns"]:
                    check_pat(p,loc,seen)
                patterns[d,i]=seen
        for n,x in sites.items():
            if not isinstance(x,list) or not x or x[0] not in SHAPES:
                raise Outside("unsupported site form in B14 desk subset")
            require(len(x)==SHAPES[x[0]],"site arity")
            if x[0]=="case":
                q,i=x[1:3]
                require(namestr(q) and natural(i),"case syntax")
                if q not in choices:
                    fault("admission","undeclared-constructor-choice",["constructor",d,n])
                elif q not in dubious and i>=choices[q]:
                    fault("admission","constructor-ordinal-out-of-range",["constructor",d,n])
            if x[0]=="literal":
                require(x[1] in pool,"unknown literal reference")
                roots.append(x[1])
            if x[0]=="call":
                require(x[1] in ds and isinstance(x[2],list) and len(x[2])==len(ds[x[1]]["parameters"]) and bool(x[2]),"call target or arity")
        visited=set()
        def walk(n,scope):
            require(n in sites and n not in visited,"exactly one rooted occurrence path")
            visited.add(n)
            x=sites[n]; k=x[0]
            if k=="local":
                require(x[1] in scope,"resolved local not in scope")
            elif k=="let":
                walk(x[1],scope)
                walk(x[2],scope|{d+"."+n})
            elif k in ("call","tuple","case"):
                kids=x[2] if k=="call" else x[1] if k=="tuple" else [x[3]]
                require(isinstance(kids,list),"site operands")
                for z in kids:
                    walk(z,scope)
        if "root" in dv:
            walk(dv["root"],{d+"."+p for p in ps})
        else:
            for i,rule in enumerate(dv["rules"]):
                walk(rule["body"],{d+".r"+str(i)+"."+p for p in patterns[d,i]})
        require(visited==set(sites),"orphan occurrence")
    rooted=set()
    visits=0
    def admit(lab,origin):
        nonlocal visits
        visits+=1
        if visits>MAX_ROOT:
            raise Capped("catalogue visits")
        rooted.add(lab)
        raw=pool[lab]; v=val(lab)
        if not natural(v) and v[0]=="case":
            n,count,j=v[1:4]
            if n not in dubious and choices.get(n)!=count:
                fault("admission","rooted-choice-descriptor",["root",origin,lab])
            if j>=count:
                fault("admission","rooted-case-ordinal",["root",origin,lab])
            admit(raw[4],origin)
        elif not natural(v):
            for x in raw[1]:
                admit(x,origin)
    for origin,lab in enumerate(roots):
        admit(lab,origin)
    sel=s["selection"]
    if observer=="linked-exact":
        d,n,i=sel
        isentry=(d,n)==(top,"entry")
        if not isentry and (d not in ds or n not in ds[d]["sites"]):
            fault("configuration","unknown-selection",["export",ctx["export"],d,n])
        elif not isentry and ds[d]["sites"][n][0] not in PAID:
            fault("admission","structural-selection",["export",ctx["export"],d,n])
        if i==0:
            fault("configuration","zero-selection-visit",["export",ctx["export"],d,n])
    return grounds,ds,top,choices,resolved,rooted,adm.get(offered[0])

def qualify_formations(s,prep):
    # Bounded subset for new fixtures only: exact local root and literal
    # forms; no inference through a rule return or a nonlocal unknown binder.
    _,ds,top,choices,raw,_,input_label=prep
    reached=set()
    pending=[top]
    while pending:
        d=pending.pop()
        if d in reached:
            continue
        reached.add(d)
        dv=ds[d]; sites=dv["sites"]
        if "rules" in dv:
            roots=[]
            for rule in dv["rules"]:
                roots.append(rule["body"])
                if all(p[0]=="var" for p in rule["patterns"]):
                    break
            live=set()
            todo=list(roots)
            while todo:
                n=todo.pop()
                if n in live:
                    continue
                live.add(n)
                x=sites[n];k=x[0]
                todo.extend(x[2] if k=="call" else x[1] if k=="tuple" else [x[3]] if k=="case" else list(x[1:]) if k=="let" else [])
        else:
            live=set(sites)
        pending.extend(sites[n][1] for n in live if sites[n][0]=="call")
        def form(n):
            x=sites[n];k=x[0]
            if k=="literal":
                return raw[x[1]]
            if k=="local" and d==top and x[1]==top+"."+dv["parameters"][0] and input_label is not None:
                return raw[input_label]
            if k=="let":
                return form(x[2])
            if k=="tuple":
                return ("tuple",tuple(form(n) for n in x[1]))
            if k=="case":
                return ("case",x[1],choices[x[1]],x[2],form(x[3]))
            if k=="call":
                raise Outside("B4 formation operand's returned form is not established in this desk subset")
            raise Outside("formation operand's nonlocal form not established in scoped desk subset")
        for n in live:
            x=sites[n]
            if x[0]=="case":
                width(form(x[3]))
            elif x[0]=="tuple":
                for k in x[1]:
                    width(form(k))

class Run:
    """One fresh purchase; full-content public projection vs typed private evidence."""
    def __init__(self,s,setup_result):
        _,self.ds,self.top,self.choices,self.pool,rooted,self.input=setup_result
        self.W,self.C=s["grant"]["W"],s["grant"]["C"]
        self.activations=1
        self.reaches=0
        self.max_depth=1
        self.commits=0
        self.visit=collections.Counter()
        self.assigned=set()
        self.evidence=[]
        self.pending=[]
        self.body_origins={} # internal, not itself a record or witness
        self.hits={self.pool[x]:x for x in rooted}
        self.hits.setdefault(EMPTY,"builtin:empty-tuple")
        self.hits.setdefault(NONE,"builtin:none")
        self.formed=0
        self.selection=tuple(s["selection"])
        self.sample=None
        self.manifest={d:("all-variable-head" if any(len(r["patterns"])==len(v["parameters"]) and all(p[0]=="var" for p in r["patterns"]) for r in v["rules"]) else "coverage-unestablished") for d,v in self.ds.items() if "rules" in v}

    def bind_ref(self,value):
        if value not in self.hits:
            self.formed+=1
            self.hits[value]=f"formed:{self.formed}"
        return self.hits[value]

    def record(self,kind,**kw):
        self.evidence.append({"kind":kind,**kw})

    def pay(self,d,n,act,k,q,stage,positions=()):
        key=d,n
        self.visit[key]+=1
        v=self.visit[key]
        w,c=q
        if k=="call":
            ids=[a[2] for a in positions]
            require(all(0<a<=self.commits for a in ids) and len(set(ids))==len(ids) and not set(ids)&self.assigned,"invalid call position witness")
            self.assigned.update(ids)
        axis="work" if w>self.W else "construction" if c>self.C else None
        e={"site":[d,n],"visit":v,"activation":act,"event":k,"request":list(q),"before":[self.W,self.C],"prefix":self.commits,
           "positions":[{"ref":r,"commit":i} for _,r,i in positions],"deficit":[max(0,w-self.W),max(0,c-self.C)],
           "limiting_root":"serial-root","axis":axis,"hold":None if axis else list(q),"stage":None if axis else stage,
           "fragments":["Quote","PairCheck" if k in ("case","tuple") else "WorkCheck"],"debit":[0,0],"after":[self.W,self.C],"commit":None,"outstanding":[0,0]}
        if axis:
            self.record("event",**e)
            raise Stop(e)
        if k in ("case","tuple"):
            value=stage["content"]
            e["stage"]={**stage,"content":show(value),"interned":value in self.hits,"ref":self.bind_ref(value)}
        self.W-=w
        self.C-=c
        self.commits+=1
        e.update(debit=[w,c],after=[self.W,self.C],commit=self.commits)
        e["fragments"]+=["Hold","Stage","Commit"]
        self.record("event",**e)
        if self.selection==(d,n,v):
            self.sample=(e["debit"],e["after"])
        return self.commits

    def match(self,p,ref,trial,reads,address):
        value,r=ref
        if p[0]=="var":
            trial[p[1]]=ref
            return None
        expected=(p[1],self.choices[p[1]],p[2])
        reads.append({"operation":"header","address":address,"ref":r,"descriptor":desc(value)})
        if natural(value) or value[0]!="case":
            return "non-case"
        if value[1:3]!=expected[:2]:
            return "choice"
        if value[3]!=expected[2]:
            return "ordinal"
        inner=value[4]
        ir=self.hits[inner]
        deep=address+[0]
        reads.append({"operation":"slot","address":deep,"ref":ir})
        if not p[3]:
            return None if inner==EMPTY else "non-empty-payload"
        return self.match(p[3][0],(inner,ir),trial,reads,deep)

    def select(self,d,positions):
        rejected=[]
        for i,row in enumerate(self.ds[d]["rules"]):
            trial={}
            reads=[]
            for j,(p,a) in enumerate(zip(row["patterns"],positions),1):
                reason=self.match(p,a[:2],trial,reads,[j])
                if reason:
                    rejected.append({"rule":i,"failing_position":j,"reason":reason,"discarded":{v:q[1] for v,q in trial.items()},"reads":reads})
                    break
            else:
                return i,trial,reads,rejected
        return None,{},[],rejected

    def eval(self,d,n,env,act,depth):
        self.reaches+=1
        if self.reaches>MAX_REACH or depth>MAX_FRAMES:
            raise Capped("desk reach/frame budget")
        self.max_depth=max(depth,self.max_depth)
        x=self.ds[d]["sites"][n]
        k=x[0]
        if k=="local":
            (y,r),bound=env[x[1]]
            i=self.pay(d,n,act,k,(1,0),{"binder":x[1],"ref":r,"binding_origin":bound})
            return y,r,i
        if k=="literal":
            y=self.pool[x[1]];r=self.hits[y]
            i=self.pay(d,n,act,k,(1,0),{"literal":x[1],"ref":r})
            return y,r,i
        if k=="let":
            y,r,i=self.eval(d,x[1],env,act,depth)
            binder=d+"."+n
            self.record("let-extension",site=[d,n],activation=act,binder=binder,ref=r,origin=i,prefix=self.commits)
            return self.eval(d,x[2],env|{binder:((y,r),self.commits)},act,depth)
        kids=x[2] if k=="call" else x[1] if k=="tuple" else [x[3]]
        args=[]
        for j,child in enumerate(kids):
            try:
                args.append(self.eval(d,child,env,act,depth))
            except Failed as failure:
                self.pending.append({"site":[d,n],"activation":act,"position":j+1,
                                     "obtained":[{"ref":r,"commit":i} for _,r,i in args]})
                raise
        if k=="call":
            f=x[1]; target=self.ds[f]
            binds=[[name,a[1]] for name,a in zip(target["parameters"],args)]
            try:
                i=self.pay(d,n,act,k,(1,0),{"callee":f,"parameters":binds},args)
            except Stop:
                if "rules" in target:
                    self.record("rule-selection",site=[d,n],visit=self.visit[d,n],caller_activation=act,callee=f,status="unreached")
                raise
            self.activations+=1
            a=self.activations
            self.max_depth=max(self.max_depth,depth+1)
            if "rules" in target:
                chosen,trial,reads,rejected=self.select(f,args)
                self.record("rule-selection",site=[d,n],visit=self.visit[d,n],caller_activation=act,
                            activation=a,callee=f,call_commit=i,status="matched" if chosen is not None else "unmatched",
                            chosen=chosen,bindings={v:q[1] for v,q in trial.items()},reads=reads,rejected=rejected)
                if chosen is None:
                    raise Failed(f,args)
                body=target["rules"][chosen]["body"]
                callee={f+".r"+str(chosen)+"."+v:(q,i) for v,q in trial.items()}
            else:
                body=target["root"]
                callee={f+"."+v:(arg[:2],i) for v,arg in zip(target["parameters"],args)}
            y,r,body_origin=self.eval(f,body,callee,a,depth+1)
            self.body_origins[i]=body_origin
            return y,r,i
        if k=="tuple":
            y=("tuple",tuple(a[0] for a in args));c=len(args)+1
            q=(sum(width(a[0]) for a in args)+c,c)
        else:
            y=("case",x[1],self.choices[x[1]],x[2],args[0][0]);q=(width(args[0][0])+2,2)
        stage_slots=[a[1] for a in args]
        i=self.pay(d,n,act,k,q,{"content":y,"slots":stage_slots},args)
        return y,self.hits[y],i

    def go(self,observer):
        d=self.top
        x=self.ds[d]
        y=self.pool[self.input];r=self.hits[y]
        alias=d+"."+x["parameters"][0]
        try:
            i=self.pay(d,"entry",1,"entry",(1,0),{"binder":alias,"ref":r})
            v,_,_=self.eval(d,x["root"],{alias:((y,r),i)},1,1)
            ordinary={"result":show(v)}
        except Stop as sc:
            ordinary={"stop":sc.event["axis"]}
        except Failed as f:
            ordinary={"failure":{"definition":f.definition,"arguments":[show(a[0]) for a in f.positions],"held":[]}}
        ordinary.update(actions=[],state=[])
        projection=dict(ordinary)
        sample=self.sample if self.sample is not None else ([0,0],[self.W,self.C])
        if observer=="linked-exact":
            projection.update(selected_debit=sample[0],available=sample[1])
        return {"disposition":"entered","projection":projection,"paid_steps":self.commits,"available":[self.W,self.C],"formed":self.formed,"activations":self.activations,"logical_depth":self.max_depth,"manifest":self.manifest,"possible_effects":(["unmatched-call"] if "coverage-unestablished" in self.manifest.values() else []),"private":self.evidence,"recovered_pending":self.pending}

def observe(s,observer,runner=Run,resolver=setup):
    try:
        prep=resolver(s,observer)
        grounds=prep[0]
        if len(grounds)>1:
            return {"disposition":"multiple-grounds","count":len(grounds),"grounds":grounds}
        if grounds:
            return {"disposition":"pre-entry","subject":s["context"]["program"],"ground":grounds[0]}
        qualify_formations(s,prep)
        return runner(s,prep).go(observer)
    except Outside as x:
        return {"disposition":"NOT RUN","reason":str(x)}
    except Capped as x:
        return {"disposition":"CAPPED","reason":str(x)}
    except Document as x:
        return {"disposition":"document-error","reason":str(x)}

def main():
    root=Path(sys.argv[1])
    specs=json.loads(root.read_text())
    if len(specs)>100:
        raise SystemExit("input count outside bounded frozen first pass")
    pack=[]
    for s in specs:
        row={"id":s["start"],"program":s["context"]["program"]}
        row.update((o,observe(s,o)) for o in ("ordinary","linked-exact"))
        pack.append(row)
    print(json.dumps(pack,sort_keys=True,separators=(",",":"),ensure_ascii=False))

if __name__=="__main__":
    main()
