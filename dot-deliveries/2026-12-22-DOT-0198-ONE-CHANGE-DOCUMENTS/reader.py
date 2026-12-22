"""Proposed E3 document/admission desk reader, not a compiler or executable gate."""
import json
from collections import Counter

PI = "reference/ocaml/PROGRAM-INPUT.md:"
E3 = "compiler/m2/editions/E3/EDITION.md:"
class Refuse(Exception):
    def __init__(self, code, cite, loc=""):
        self.row = {"reason":code,"source":cite,"place":loc}
class Open(Exception):
    pass
def need(p, code, cite, loc=""):
    if not p:
        raise Refuse(code,cite,loc)

def read(raw, observer):
    """Classifies proposed document and pre-entry grounds, not runtime completion."""
    try:
        if len(raw)>5_000_000: raise Open("CAPPED desk byte bound")
        txt=raw.decode("utf-8","strict")
        # PI 15 excludes all escapes and controls within strings.
        in_s=False
        for ch in txt:
            if in_s:
                need(ch!="\\" and ord(ch)>=32,"string-spelling",PI+"15")
                if ch=='"': in_s=False
            elif ch=='"': in_s=True
        def obj(pairs):
            keys=[k for k,v in pairs]
            need(len(set(keys))==len(keys),"repeated-member",PI+"15")
            return dict(pairs)
        def nat(s):
            need(s=="0" or (s[0] in "123456789" and s.isascii() and s.isdigit()),"natural-token",PI+"15")
            if len(s)>1000: raise Open("CAPPED desk integer conversion bound")
            return int(s)
        def bad(s): raise Refuse("non-natural-token",PI+"15")
        d=json.loads(txt,object_pairs_hook=obj,parse_int=nat,parse_float=bad,parse_constant=bad)
        def lexical(x,depth=0):
            if isinstance(x,(dict,list)):
                need(depth<64,"container-depth",PI+"15")
                for v in (x.values() if type(x)==dict else x): lexical(v,depth+1)
            else: need(type(x) in (str,int,type(None)),"non-grammar-scalar",PI+"15")
        lexical(d)
        return validate(d,observer)
    except UnicodeError: return {"status":"REFUSAL","reason":"UTF8","source":PI+"15"}
    except json.JSONDecodeError: return {"status":"REFUSAL","reason":"JSON-syntax","source":PI+"15,65"}
    except Refuse as ex: return {"status":"REFUSAL",**ex.row}
    except (Open,RecursionError) as ex: return {"status":"OPEN","reason":str(ex) or "desk recursion cap","source":"PROPOSED bound"}

def validate(d,observer):
    grounds=[]
    def ground(c,source,place): grounds.append({"reason":c,"source":source,"place":place})
    def obj(x,k,loc,optional=()):
        need(type(x)==dict,"object-required",PI+"15",loc)
        need(not (set(x)-set(k)-set(optional)),"unknown-member",E3+"11; "+PI+"15",loc)
        need(set(k)<=set(x),"missing-required-member",E3+"11; "+PI+"15,19-31",loc)
    def arr(x,loc,n=None):
        need(type(x)==list,"array-required",PI+"19-47; "+E3+"13,15",loc)
        if n is not None: need(len(x)==n,"array-arity",E3+"11,13,15,120",loc)
        return x
    def string(x,loc):
        need(type(x)==str,"string-required",PI+"19-47; "+E3+"11,13,15,120",loc)
        return x
    def number(x,loc):
        need(type(x)==int and x>=0,"natural-required",PI+"15,19-31; "+E3+"13,15",loc)
        return x
    def names(x,loc,kind):
        s=string(x,loc)
        need(s!="" and "." not in s and (kind not in ("site","parameter") or s!="entry"),"written-name",PI+"11,53; "+E3+"15",loc)
        return s
    def sel(x,loc):
        arr(x,loc,3);string(x[0],loc);string(x[1],loc);number(x[2],loc)
        return x
    obj(d,("batch","start","context","pool","admissions","offered","grant","declarations","program","selection","builtin_pool"),"/")
    string(d["batch"],"/batch");string(d["start"],"/start")
    c=d["context"];obj(c,("admission","admission_map","build","descriptors","export","program","schedule","scope"),"/context")
    for k in ("admission","admission_map","build","export","program","scope"): string(c[k],"/context/"+k)
    need(c["export"]=="b" and c["scope"]=="serial-root","export/scope",E3+"11", "/context")
    ds=c["descriptors"];obj(ds,("canonical","hash","profile"),"/context/descriptors")
    for k,v in ds.items(): string(v,"/context/descriptors/"+k)
    profile=ds["profile"]
    if profile not in ("a3a-pair","a3b-pair"): raise Open("profile dispatch outside E3 (E3 100)")
    selection=sel(d["selection"],"/selection")
    s=c["schedule"]
    if type(s)==str: need(s=="no-external-interruption","schedule-string",E3+"120","/context/schedule")
    else:
        obj(s,("selection","after","cause"),"/context/schedule")
        sel(s["selection"],"/context/schedule/selection");string(s["cause"],"/context/schedule/cause")
        need(type(s["after"])==str and s["after"] in ("before-quote","hold","commit"),"schedule-phase",E3+"120,122","/context/schedule/after")
    g=d["grant"];obj(g,(),"/grant",("W","C"))
    for k,v in g.items(): number(v,"/grant/"+k)
    if set(g)!={"W","C"}: ground("missing-required-grant",E3+"81,102","/grant")
    pool=d["pool"];need(type(pool)==dict,"pool-map",E3+"13","/pool")
    for k,v in pool.items():
        loc="/pool/"+k
        if type(v)==int: number(v,loc);continue
        arr(v,loc);need(len(v)>0 and type(v[0])==str,"pool-tag",E3+"13",loc)
        if v[0]=="natural":
            arr(v,loc,3);w=number(v[1],loc);sbits=string(v[2],loc)
            need(w>=1 and len(sbits)==w and set(sbits)<={"0","1"} and (w==1 or sbits[-1]=="1"),"binary-width/spelling",E3+"13; "+PI+"113",loc)
        elif v[0]=="tuple":
            arr(v,loc,2);arr(v[1],loc)
            for z in v[1]: string(z,loc);need(z in pool,"dangling-catalogue-reference",E3+"13",loc)
        elif v[0]=="case":
            arr(v,loc,5);string(v[1],loc);number(v[2],loc);number(v[3],loc);string(v[4],loc)
            need(v[4] in pool,"dangling-catalogue-reference",E3+"13",loc)
        else: raise Refuse("pool-tag",E3+"13",loc)
    contents={};active=set()
    def content(k):
        if k in contents:return contents[k]
        need(k not in active,"catalogue-cycle",E3+"13","/pool/"+k)
        active.add(k);v=pool[k]
        if type(v)==int: result=("N",v)
        elif v[0]=="natural": result=("N",int(v[2][::-1],2))
        elif v[0]=="tuple": result=("T",tuple(content(z) for z in v[1]))
        else: result=("K",v[1],v[2],v[3],content(v[4]))
        active.remove(k);contents[k]=result;return result
    for k in pool:content(k)
    need(len(set(contents.values()))==len(contents),"duplicate-content",E3+"13","/pool")
    adm=d["admissions"];need(type(adm)==dict,"admissions-map",PI+"26; "+E3+"11","/admissions")
    for k,v in adm.items():
        string(v,"/admissions/"+k);need(v in pool,"dangling-admission",E3+"102","/admissions/"+k)
    offered=arr(d["offered"],"/offered",1);h=string(offered[0],"/offered/0")
    roots=[]
    if h not in adm: ground("unadmitted-handle",E3+"85,102","/offered/0")
    else: roots.append((adm[h],"/offered/0"))
    for i,r in enumerate(arr(d["builtin_pool"],"/builtin_pool")):
        string(r,"/builtin_pool");need(r in pool,"dangling-reserved-root",E3+"11,13","/builtin_pool");roots.append((r,"/builtin_pool/"+str(i)))
    decl=d["declarations"]
    if type(decl)==dict: pairs=list(decl.items())
    else:
        pairs=arr(decl,"/declarations")
        for x in pairs: arr(x,"/declarations",2)
    built={"option":2,"order":3,"truth":2};mult=Counter();choice=dict(built)
    for i,(name,count) in enumerate(pairs):
        string(name,"/declarations");number(count,"/declarations")
        loc="/declarations/"+str(i)
        if name in built: ground("built-in-choice-redeclared",E3+"86,104",loc)
        if mult[name]: ground("duplicate-choice-declaration",E3+"86,104",loc)
        mult[name]+=1;choice[name]=count
    for name,n in mult.items():
        if name in built or n!=1: choice[name]=None
    def choice_check(name,j,loc,missing,rang):
        if name not in choice: ground(missing,E3+"88-97,106",loc)
        elif j is not None and choice[name] is not None and j>=choice[name]: ground(rang,E3+"88-97,106",loc)
    p=d["program"];obj(p,("entry","definitions"),"/program")
    entry=string(p["entry"],"/program/entry")
    defs=p["definitions"];need(type(defs)==dict,"definition-map",PI+"30; "+E3+"15","/program/definitions")
    need(entry in defs,"entry-reference",E3+"11,15","/program/entry")
    for dn,f in defs.items():
        names(dn,"/program/definitions","definition")
        floc="/program/definitions/"+dn
        obj(f,("parameters","sites"),floc,("root","rules"))
        need(("root" in f)!=("rules" in f),"definition-root-XOR-rules",E3+"15",floc)
        ps=arr(f["parameters"],floc+"/parameters")
        for z in ps:names(z,floc+"/parameters","parameter")
        need(len(set(ps))==len(ps),"duplicate-parameter",E3+"15",floc)
        if dn==entry: need("root" in f and len(ps)==1,"plain-unary-entry",E3+"11",floc)
        sites=f["sites"];need(type(sites)==dict,"site-map",E3+"15",floc)
        for sn in sites:names(sn,floc+"/sites","site")
        need(not set(ps)&set(sites),"parameter-site-name-overlap",PI+"11,53",floc)
    def patt(x,loc,variables):
        arr(x,loc);need(len(x)>0 and type(x[0])==str,"pattern-tag",E3+"15",loc)
        if x[0]=="var":
            arr(x,loc,2);names(x[1],loc,"variable")
            if x[1] in variables: ground("duplicate-pattern-variable",E3+"95,106",loc)
            variables.add(x[1]);return
        need(x[0]=="con","pattern-tag",E3+"15",loc)
        arr(x,loc,4);string(x[1],loc);number(x[2],loc)
        arr(x[3],loc);need(len(x[3])<=1,"constructor-pattern-child-count",E3+"15",loc)
        choice_check(x[1],x[2],loc,"undeclared-pattern-choice","pattern-alternative-out-of-range")
        for y in x[3]: patt(y,loc+"/3/0",variables)
    children={}
    for dn,f in defs.items():
        floc="/program/definitions/"+dn
        seen=set()
        def visit(sn,env):
            string(sn,floc)
            need(sn in f["sites"],"site-reference",PI+"53; "+E3+"15",floc)
            need(sn not in seen,"not-tree",E3+"15; "+PI+"53",floc+"/sites/"+sn)
            seen.add(sn);loc=floc+"/sites/"+sn;n=f["sites"][sn]
            arr(n,loc);need(len(n)>0 and type(n[0])==str,"node-tag",E3+"15",loc)
            t=n[0];sizes={"local":2,"literal":2,"let":3,"call":3,"tuple":2,"case":4,"case_of":5,"prim":3,"length":2,"get":3}
            need(t in sizes,"node-tag",E3+"11,15",loc);arr(n,loc,sizes[t])
            cs=[]
            if t=="local":
                string(n[1],loc);need(env.count(n[1])==1,"local-scope",PI+"11,53; "+E3+"15",loc)
            elif t=="literal":
                string(n[1],loc);need(n[1] in pool,"literal-reference",PI+"53; "+E3+"15",loc);roots.append((n[1],loc))
            elif t=="let": cs=[(n[1],env),(n[2],env+[dn+"."+sn])]
            elif t=="call":
                string(n[1],loc);need(n[1] in defs,"call-target",PI+"53; "+E3+"15",loc)
                arr(n[2],loc);need(len(n[2])>0 and len(n[2])==len(defs[n[1]]["parameters"]),"call-arity",E3+"11,15",loc)
                cs=[(z,env) for z in n[2]]
            elif t=="tuple": cs=[(z,env) for z in arr(n[1],loc)]
            elif t=="case":
                string(n[1],loc);number(n[2],loc);choice_check(n[1],n[2],loc,"undeclared-choice","case-number-out-of-range");cs=[(n[3],env)]
            elif t=="case_of":
                string(n[2],loc);choice_check(n[2],None,loc,"undeclared-analysis-choice","")
                if profile=="a3a-pair":ground("missing-operation-row:analysis",E3+"98,106",loc)
                cs=[(n[1],env)];used=set();count=choice.get(n[2])
                for i,b in enumerate(arr(n[3],loc)):
                    arr(b,loc,2);j=number(b[0],loc)
                    if j in used: ground("duplicate-branch-number",E3+"91,106",loc)
                    used.add(j)
                    if count is not None and j>=count: ground("branch-number-out-of-range",E3+"91,106",loc)
                    cs.append((b[1],env+[dn+"."+sn+".b"+str(i)]))
                if n[4] is None:
                    if count is not None and len([j for j in used if j<count])!=count:ground("incomplete-case-coverage",E3+"92,106",loc)
                else: cs.append((n[4],env))
            elif t=="prim":
                need(type(n[1])==str and n[1] in ("add","sub","compare"),"primitive-tag",E3+"11,15",loc)
                arr(n[2],loc,2)
                cs=[(n[2][0],env)] if n[2][0]==n[2][1] else [(z,env) for z in n[2]]
            elif t=="length":cs=[(n[1],env)]
            elif t=="get":cs=[(n[1],env),(n[2],env)]
            for z,e in cs: visit(z,e)
            children[(dn,sn)]=[z for z,e in cs]
        if "root" in f:visit(f["root"],[dn+"."+x for x in f["parameters"]])
        else:
            rules=arr(f["rules"],floc+"/rules")
            if not rules: ground("empty-rule-definition",E3+"93,106",floc)
            if profile=="a3a-pair":ground("missing-operation-row:rule-selection",E3+"98,106",floc)
            for i,r in enumerate(rules):
                rloc=floc+"/rules/"+str(i);obj(r,("patterns","body"),rloc)
                ps=arr(r["patterns"],rloc)
                if len(ps)!=len(f["parameters"]):ground("rule-head-arity",E3+"94,106",rloc)
                variables=set()
                for j,x in enumerate(ps):patt(x,rloc+"/patterns/"+str(j),variables)
                visit(r["body"],[dn+".r"+str(i)+"."+x for x in variables])
        need(seen==set(f["sites"]),"disconnected-site",E3+"15; "+PI+"53",floc)
    def priced(dn,sn):
        if dn not in defs:return None
        if sn=="entry":return dn==entry
        if sn not in defs[dn]["sites"]: return None
        return defs[dn]["sites"][sn][0] not in ("let","case_of")
    if type(c["schedule"])==dict:
        a,b,v=c["schedule"]["selection"]
        need(priced(a,b) is True and v>0,"schedule-selection",E3+"120","/context/schedule/selection")
    a,b,v=selection
    if observer=="linked-exact":
        if not v:ground("visit-zero",E3+"82,102","/selection")
        z=priced(a,b)
        if z is None:ground("unknown-occurrence",E3+"83,102","/selection")
        elif not z:ground("structural-selection",E3+"84,102","/selection")
    # The input trees are tiny; A04 reserved-path walk limit details aren't inferred
    # beyond the explicitly named E3 sources. Cap at 100000 visits in this model.
    visits=0
    def rooted(k,loc):
        nonlocal visits
        visits+=1
        if visits>100000: raise Open("CAPPED desk root-path walk")
        val=pool[k]
        if type(val)!=list:return
        if val[0]=="case":
            nm,cnt,j,child=val[1:]
            if nm not in choice or (choice[nm] is not None and choice[nm]!=cnt):ground("choice-descriptor-outside-program",E3+"87,104",loc+"/"+k)
            if j>=cnt:ground("root-case-number-out-of-range",E3+"87,104",loc+"/"+k)
            rooted(child,loc+"/"+k)
        elif val[0]=="tuple":
            for child in val[1]: rooted(child,loc+"/"+k)
    for k,loc in roots:rooted(k,loc)
    if grounds:return {"status":"PRE_ENTRY","count":len(grounds),"class":"single-report" if len(grounds)==1 else "multiple-fault-tool-error","grounds":grounds,"source":E3+"75,108"}
    # B14 fixed point, live rules through the first wholly variable head.
    reached=set(); todo=[entry]
    while todo:
        dn=todo.pop()
        if dn in reached:continue
        reached.add(dn)
        f=defs[dn];site=f["sites"]
        queue=[f["root"]] if "root" in f else []
        if "rules" in f:
            for r in f["rules"]:
                queue.append(r["body"])
                if all(x[0]=="var" for x in r["patterns"]):break
        while queue:
            sn=queue.pop();n=site[sn];queue.extend(children[(dn,sn)])
            if n[0]=="call":todo.append(n[1])
            operands=n[2] if n[0]=="prim" else n[1:] if n[0] in ("get","length") else []
            for z in operands:
                while site[z][0]=="let": z=site[z][2]
                need(site[z][0]!="case_of","B14-live-analysis-operand",E3+"112",dn+"."+sn)
    return {"status":"RIGHT_START","reason":"zero grounds; B14 passed","source":E3+"75,108,112"}
