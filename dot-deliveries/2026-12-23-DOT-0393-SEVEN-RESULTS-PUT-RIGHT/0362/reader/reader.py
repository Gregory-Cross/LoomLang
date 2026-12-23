'''Independent normalized E3 admission model; see README.'''
import json, re, sys
from collections import Counter
class Invalid(Exception): pass
class Unavailable(Exception): pass
def need(p,msg):
    if not p: raise Invalid(msg)
def unsupported(p,msg):
    if not p: raise Unavailable(msg)
def obj(x,required=(),optional=()):
    need(type(x) is dict,"object required")
    need(set(required)<=set(x)<=set(required)|set(optional),"object members")
    return x
def arr(x,n=None):
    need(type(x) is list and (n is None or len(x)==n),"array shape")
    return x
def nat(x):need(type(x) is int and x>=0,"natural required");return x
def string(x):
    need(type(x) is str and not any(0xd800<=ord(c)<=0xdfff for c in x),"Unicode string required")
    return x
def ident(x):
    string(x);need(bool(x),"empty identifier")
    unsupported(bool(re.fullmatch('[A-Za-z_][A-Za-z0-9_-]*',x)),"identifier outside normalized subset")
    return x
def pairs(p):
    result={}
    for k,v in p:
        need(k not in result,"duplicate JSON key")
        result[k]=v
    return result
def no_number(x):raise Invalid("non-natural JSON number")
def all_strings(xs):return [string(x) for x in arr(xs)]
BUILTINS={"option":2,"order":3,"truth":2}
STRUCTURAL={"let","case_of"}
def check_normalized(d):
    obj(d,["profile","entry","choices","pool","builtin_pool","definitions","admission_map","offered","grant","observer","selection","schedule"])
    profile=string(d["profile"]);unsupported(profile in {"a3a-pair","a3b-pair"},"profile outside normalized E3")
    entry=ident(d["entry"]);observer=string(d["observer"]);need(observer in {"ordinary","linked-exact"},"observer")
    grant=obj(d["grant"],(),["W","C"])
    for n in grant.values():nat(n)
    def selection(x):
        x=arr(x,3);string(x[0]);string(x[1]);nat(x[2]);return x
    sel=selection(d["selection"])
    grounds=[]
    def ground(c,**details):grounds.append(dict(cause=c,**details));need(len(grounds)<=100000,"ground bound")
    if len(grant)!=2:ground("missing-required-grant")
    decls=[]
    for pair in arr(d["choices"]):
        name,count=arr(pair,2);string(name);nat(count)
        need(not set(name)&set(".(),⟨⟩"),"choice name")
        if name in BUILTINS:ground("built-in-choice-redeclared",choice=name)
        if any(name==n for n,c in decls):ground("duplicate-choice-declaration",choice=name)
        decls.append((name,count))
    counts=Counter(n for n,c in decls)
    resolved={n:c for n,c in BUILTINS.items() if n not in counts}
    resolved.update((n,c) for n,c in decls if counts[n]==1 and n not in BUILTINS)
    known=set(BUILTINS)|set(counts)
    pool=d["pool"];need(type(pool) is dict,"pool map")
    node={}
    for label,v in pool.items():
        string(label)
        if type(v) is int:node[label]=("natural",nat(v));continue
        a=arr(v);need(len(a)>0,"pool tagged value");t=string(a[0])
        if t=="natural":
            _,w,s=arr(a,3);nat(w);string(s)
            need(w==len(s) and w>0 and all(c in "01" for c in s) and (s[-1]=="1" or s=="0"),"binary natural")
            node[label]=("natural",int(s[::-1],2))
        elif t=="tuple":node[label]=("tuple",tuple(all_strings(arr(a,2)[1])))
        elif t=="case":
            _,name,count,j,payload=arr(a,5);node[label]=("case",string(name),nat(count),nat(j),string(payload))
        else:raise Invalid("pool tag")
    def children(l):
        n=node[l]
        return n[1] if n[0]=="tuple" else (n[4],) if n[0]=="case" else ()
    # Structural uniqueness even off root. Postorder; no expansion.
    canonical={};visiting=set();done={};seq=0
    def key(l):
        nonlocal seq
        need(l in node,"dangling pool reference")
        if l in done:return done[l]
        need(l not in visiting,"pool cycle");visiting.add(l)
        n=node[l];ids=tuple(key(c) for c in children(l))
        k=n if n[0]=="natural" else (n[0],ids) if n[0]=="tuple" else (*n[:4],ids[0])
        need(k not in canonical,"duplicate pool content")
        seq+=1;canonical[k]=seq;done[l]=seq;visiting.remove(l)
        return seq
    for l in pool:key(l)
    offered=string(d["offered"]);amap=d["admission_map"];need(type(amap) is dict,"admission map")
    for h,l in amap.items():string(h);need(string(l) in node,"dangling admission map")
    if offered not in amap:ground("unadmitted-handle")
    roots=[] if offered not in amap else [(amap[offered],{"root":"input","handle":offered})]
    reserved=all_strings(d["builtin_pool"])
    for l in reserved:
        need(l in node,"unresolved reserved root")
        n=node[l]
        unsupported(n==("tuple",()) or (n[0]=="case" and n[1:4]==("option",2,0) and node[n[4]]==("tuple",())),"reserved label outside normalized empty/none model")
    defs=d["definitions"];need(type(defs) is dict,"definitions map")
    arities={};site_tables={};form={}
    for dn,df in defs.items():
        ident(dn);obj(df,["params","sites"],["root","rules"])
        need(("root" in df)!=("rules" in df),"one root or rules")
        params=[ident(v) for v in arr(df["params"])]
        need("entry" not in params and len(set(params))==len(params),"parameter uniqueness")
        arities[dn]=len(params);sites=df["sites"];need(type(sites) is dict,"sites map")
        for sn in sites:ident(sn);need(sn!="entry","reserved occurrence")
        site_tables[dn]=sites;form[dn]={}
    need(entry in defs and arities[entry]==1 and "root" in defs[entry],"plain unary entry")
    def tag_ground(name,j,cause1,cause2,where):
        if name not in known:ground(cause1,choice=name,**where)
        elif name in resolved and j>=resolved[name]:ground(cause2,choice=name,alternative=j,count=resolved[name],**where)
    live_bodies={}
    for dn,df in defs.items():
        sites=site_tables[dn];parsed=form[dn];incoming=Counter()
        for sn,expr in sites.items():
            a=arr(expr);need(bool(a),"site form");op=string(a[0]);edges=[];extra=None
            where=dict(definition=dn,occurrence=sn)
            if op=="local":_,b=arr(a,2);string(b);extra=b
            elif op=="literal":
                _,l=arr(a,2);need(string(l) in node,"unknown literal")
                roots.append((l,dict(root="literal",**where)))
            elif op=="let":_,i,b=arr(a,3);edges=[string(i),string(b)]
            elif op=="call":
                _,target,args=arr(a,3);string(target);edges=all_strings(args)
                need(target in arities and len(edges)>0 and len(edges)==arities[target],"call target/arity");extra=target
            elif op=="tuple":edges=all_strings(arr(a,2)[1])
            elif op=="case":
                _,name,j,p=arr(a,4);string(name);nat(j);edges=[string(p)]
                tag_ground(name,j,"undeclared-choice","case-number-out-of-range",where)
            elif op=="case_of":
                _,sub,name,branches,els=arr(a,5);string(name);edges=[string(sub)];seen=set();valid=set()
                if profile=="a3a-pair":ground("missing-operation-row",operation="analysis",**where)
                if name not in known:ground("undeclared-analysis-choice",choice=name,**where)
                for k,br in enumerate(arr(branches)):
                    j,b=arr(br,2);nat(j);edges.append(string(b))
                    if j in seen:ground("duplicate-branch-number",choice=name,alternative=j,position=k,**where)
                    if name in resolved:
                        if j>=resolved[name]:ground("branch-number-out-of-range",choice=name,alternative=j,position=k,count=resolved[name],**where)
                        else:valid.add(j)
                    seen.add(j)
                if els is not None:edges.append(string(els))
                elif name in resolved and len(valid)!=resolved[name]:ground("incomplete-case-coverage",**where)
                extra=len(branches)
            elif op=="prim":
                _,p,args=arr(a,3);need(string(p) in {"add","sub","compare"},"primitive")
                edges=all_strings(arr(args,2))
            elif op=="get":_,t,i=arr(a,3);edges=[string(t),string(i)]
            elif op=="length":_,t=arr(a,2);edges=[string(t)]
            else:raise Invalid("unknown site form")
            unique=list(dict.fromkeys(edges)) if op=="prim" else edges
            for child in unique:need(child in sites,"dangling child");incoming[child]+=1
            parsed[sn]=(op,edges,extra)
        rootscope=[]
        if "root" in df:
            rootscope.append((string(df["root"]),{dn+"."+p for p in df["params"]}))
            live_bodies[dn]=[df["root"]]
        else:
            rules=arr(df["rules"])
            if profile=="a3a-pair":ground("missing-operation-row",definition=dn,operation="rule-selection")
            if not rules:ground("empty-rule-definition",definition=dn)
            live_bodies[dn]=[];covered=False
            for ri,rule in enumerate(rules):
                obj(rule,["patterns","body"]);patterns=arr(rule["patterns"]);body=string(rule["body"]);varset=set()
                if len(patterns)!=arities[dn]:ground("rule-head-arity",definition=dn,rule=ri,expected=arities[dn],observed=len(patterns))
                def pattern(p,i,depth):
                    a=arr(p);need(a,"pattern")
                    where=dict(definition=dn,rule=ri,parameter_position=i,payload_depth=depth)
                    if a[0]=="var":
                        _,v=arr(a,2);ident(v)
                        if v in varset:ground("duplicate-pattern-variable",variable=v,**where)
                        varset.add(v);return
                    need(a[0]=="con","pattern form");_,name,j,kids=arr(a,4);string(name);nat(j);arr(kids);need(len(kids)<=1,"pattern children")
                    tag_ground(name,j,"undeclared-pattern-choice","pattern-alternative-out-of-range",where)
                    for kid in kids:pattern(kid,i,depth+1)
                for i,p in enumerate(patterns,1):pattern(p,i,0)
                rootscope.append((body,{f"{dn}.r{ri}.{v}" for v in varset}))
                if not covered:live_bodies[dn].append(body)
                if all(p[0]=="var" for p in patterns):covered=True
        for r,scope in rootscope:need(r in sites,"unknown root");incoming[r]+=1
        need(all(incoming[s]==1 for s in sites),"site tree/sharing")
        visited=set()
        def visit(s,scope):
            need(s not in visited,"site cycle/multiple reach");visited.add(s)
            op,edges,extra=parsed[s]
            if op=="local":need(extra in scope,"local not resolved in scope")
            if op=="let":
                visit(edges[0],scope)
                b=f"{dn}.{s}";need(b not in scope,"ambiguous binder")
                visit(edges[1],scope|{b})
            elif op=="case_of":
                visit(edges[0],scope)
                for k,e in enumerate(edges[1:1+extra]):visit(e,scope|{f"{dn}.{s}.b{k}"})
                for e in edges[1+extra:]:visit(e,scope)
            else:
                for e in dict.fromkeys(edges):visit(e,scope)
        for r,scope in rootscope:visit(r,scope)
        need(visited==set(sites),"disconnected site")
    def site_kind(sel):
        dn,sn,_=sel
        if dn not in defs:return "unknown"
        if sn=="entry":return "priced" if dn==entry else "structural"
        if sn not in form[dn]:return "unknown"
        return "structural" if form[dn][sn][0] in STRUCTURAL else "priced"
    if observer=="linked-exact":
        if sel[2]==0:ground("visit-zero")
        k=site_kind(sel)
        if k=="unknown":ground("unknown-occurrence")
        elif k=="structural":ground("structural-selection")
    schedule=d["schedule"]
    if schedule!="no-external-interruption":
        obj(schedule,["selection","after","cause"]);target=selection(schedule["selection"])
        need(target[2]>0 and site_kind(target)=="priced","schedule target")
        need(string(schedule["after"]) in {"before-quote","hold","commit"},"schedule phase");string(schedule["cause"])
    visits=0
    def walk(root,where,dedup=None):
        nonlocal visits
        stack=[(root,(root,))]
        while stack:
            l,path=stack.pop()
            if dedup is not None:
                if l in dedup:continue
                dedup.add(l);need(len(dedup)<=100000,"reserved path bound")
            else:
                visits+=1;need(visits<=100000,"root path bound")
            n=node[l]
            if n[0]=="case":
                _,name,count,j,p=n
                details=dict(**where,reference=root,catalogue_reference=l,path=list(path),choice=name,count=count,alternative=j)
                if name not in known or (name in resolved and resolved[name]!=count):ground("choice-descriptor-outside-program",**details)
                if j>=count:ground("root-case-number-out-of-range",**details)
            for c in reversed(children(l)):stack.append((c,path+(c,)))
    for r,w in roots:walk(r,w)
    dedup=set()
    for r in reserved:walk(r,{"root":"builtin"},dedup)
    if grounds:return ("PRE-ENTRY-ONE" if len(grounds)==1 else "PRE-ENTRY-MULTIPLE",grounds)
    pending=[entry];seen_defs=set()
    while pending:
        dn=pending.pop()
        if dn in seen_defs:continue
        seen_defs.add(dn);parsed=form[dn];work=list(live_bodies[dn]);seen_sites=set()
        while work:
            s=work.pop()
            if s in seen_sites:continue
            seen_sites.add(s);op,edges,extra=parsed[s]
            if op=="call":pending.append(extra)
            if op in {"prim","get","length"}:
                for e in edges:
                    while parsed[e][0]=="let":e=parsed[e][1][1]
                    if parsed[e][0]=="case_of":return ("B14-REFUSAL",{"definition":dn,"occurrence":s,"operand":e})
            work.extend(edges)
    return "ADMITTED-SUBSET",None
def check(raw):
    try:
        need(type(raw) is bytes,"raw bytes required")
        unsupported(len(raw)<=8000000,"normalized resource limit")
        d=json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=no_number,parse_float=no_number)
        if type(d) is dict and ("context" in d or "program" in d or "descriptors" in d):
            raise Unavailable("raw M2-offer-1 envelope requires bound PI/descriptor and adapter; no exact acceptance")
        return check_normalized(d)
    except Invalid as e:return "DOCUMENT-ERROR",str(e)
    except (UnicodeError,json.JSONDecodeError) as e:return "DOCUMENT-ERROR",str(e)
    except (Unavailable,RecursionError,ValueError,MemoryError) as e:return "UNSUPPORTED",str(e)
if __name__=="__main__":
    print(json.dumps(check(sys.stdin.buffer.read()),ensure_ascii=False))
