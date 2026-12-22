"""Independent finite desk model of normalized ordinary E3 clauses.

Not an E3 parser: inputs are our own positive, recursively structured notation.
No existing code, binary, graph-index or transport processing. Source references:
E3 11,13,15,75-112,120 and PI 14,18,56,114-128.
"""
from collections import Counter
BUILTINS={"option":2,"order":3,"truth":2}
PRICED={"local","literal","call","tuple","case","prim","length","get"}
TOP={"label","route","export","scope","grant","offered","admitted","declarations",
     "definitions","entry","catalogue","reserved","selection","schedule"}
def node(op,id,**fields): return dict(op=op,id=id,**fields)
def good_name(s): return isinstance(s,str) and bool(s) and "." not in s
def ground(cause,locus,**extras): return {"cause":cause,"locus":locus,**extras}
def classify(d,observer):
    doc=[]; grounds=[]; sites={}; live={}
    def err(reason): doc.append(reason)
    if set(d)!=TOP: return {"kind":"document","reasons":["desk-top-shape"],"exit_model":2}
    if d["route"] not in ("a3a-pair","a3b-pair"):
        return {"kind":"delegated-profile","exit_model":None}
    if d["export"]!="b": err("export")
    if d["scope"]!="serial-root": err("scope")
    if len(d["offered"])!=1: err("offered-arity")
    if not set(d["grant"])<={"W","C"}: err("grant-members")
    if any(type(v)!=int or v<0 for v in d["grant"].values()): err("grant-natural")
    definitions=d["definitions"]
    entry=d["entry"]
    if entry not in definitions or len(definitions[entry].get("params",[]))!=1 or "root" not in definitions[entry]:
        err("plain-unary-entry")
    # Declaration resolution is intentionally independent of written content order.
    declared=Counter(n for n,c in d["declarations"]); allcounts=dict(BUILTINS)
    seen=set()
    for i,(name,count) in enumerate(d["declarations"]):
        if any(x in name for x in ".(),⟨⟩"): err("choice-spelling")
        if name in BUILTINS:
            grounds.append(ground("built-in-choice-redeclared",["declaration",i],choice=name))
        if name in seen:
            grounds.append(ground("duplicate-choice-declaration",["declaration",i],choice=name))
        seen.add(name)
        if name not in BUILTINS and declared[name]==1: allcounts[name]=count
        else: allcounts.pop(name,None)
    existing=set(BUILTINS)|set(declared)
    def choice(name,missing,loc,**extras):
        if name not in existing: grounds.append(ground(missing,loc,choice=name,**extras))
        return allcounts.get(name)
    def catalogue(label,where):
        # Model stores only a scalar or safe single rooted case descriptor.
        val=d["catalogue"][label]
        if isinstance(val,dict):
            n,c=val["choice"],val["count"]
            if n not in existing or (n in allcounts and allcounts[n]!=c):
                grounds.append(ground("choice-descriptor-outside-program",where,choice=n,count=c))
    # Invariant: references & storage range are valid by construction. No malformed payloads.
    for h in d["offered"]:
        if h not in d["admitted"]: grounds.append(ground("unadmitted-handle",["handle",h]))
        else: catalogue(d["admitted"][h],["input",h])
    for label in d["reserved"]: catalogue(label,["builtin",label])
    def pattern(p,f,r,j,depth,vars):
        loc=["rule-head",f,r,j,depth]
        if p["op"]=="var":
            x=p["name"]
            if not good_name(x): err("variable-spelling")
            if x in vars: grounds.append(ground("duplicate-pattern-variable",loc,variable=x))
            vars.add(x)
        else:
            choice(p["choice"],"undeclared-pattern-choice",loc)
            if p.get("child"): pattern(p["child"],f,r,j,depth+1,vars)
    def walk(n,f,scope,active):
        ident=n["id"]; op=n["op"]; loc=["occurrence",f,ident]
        if not good_name(ident) or ident=="entry": err("site-spelling")
        if ident in definitions[f]["params"]: err("parameter-site-spelling")
        sites[f][ident]=op
        if active: live[f].append(n)
        def w(child,sc=scope): walk(child,f,sc,active)
        if op=="local":
            if scope.count(n["binder"])!=1: err("binder-unique-in-scope")
        elif op=="literal": catalogue(n["label"],["literal",f,ident])
        elif op=="let":
            w(n["init"]); w(n["body"],scope+[f+"."+ident])
        elif op=="call":
            target=n["target"]; args=n["args"]
            if len(args)==0 or len(args)!=len(definitions[target]["params"]): err("positive-call-arity")
            for a in args: w(a)
        elif op=="tuple":
            for a in n["fields"]: w(a)
        elif op=="case":
            choice(n["choice"],"undeclared-choice",["constructor",f,ident],alternative=n["alt"])
            w(n["payload"])
        elif op=="analysis":
            name=n["choice"]; count=choice(name,"undeclared-analysis-choice",loc)
            if d["route"]=="a3a-pair": grounds.append(ground("missing-operation-row",loc,operation="analysis"))
            used=set()
            w(n["subject"])
            for i,(num,body) in enumerate(n["branches"]):
                if num in used: grounds.append(ground("duplicate-branch-number",loc,position=i))
                used.add(num)
                w(body,scope+[f+"."+ident+".b"+str(i)])
            if n["else"] is not None: w(n["else"])
            elif count is not None and len(used)!=count:
                grounds.append(ground("incomplete-case-coverage",loc))
        elif op=="prim":
            if n["operator"] not in ("add","sub","compare"): err("primitive-spelling")
            # repeated written positions are an explicit healthy marker, not corrupted graph sharing.
            w(n["left"])
            if not n.get("repeat"): w(n["right"])
        elif op=="length": w(n["subject"])
        elif op=="get": w(n["subject"]); w(n["index"])
        else: err("unknown-ordinary-form")
    for f,defn in definitions.items():
        sites[f]={}; live[f]=[]
        params=defn["params"]
        if not good_name(f): err("definition-spelling")
        if any(not good_name(n) or n=="entry" for n in params): err("parameter-spelling")
        if len(set(params))!=len(params): err("distinct-parameters")
        if "root" in defn:
            walk(defn["root"],f,[f+"."+a for a in params],True)
        else:
            if d["route"]=="a3a-pair": grounds.append(ground("missing-operation-row",["definition",f],operation="rule-selection"))
            if not defn["rules"]: grounds.append(ground("empty-rule-definition",["definition",f]))
            active=True
            for r,rule in enumerate(defn["rules"]):
                pats=rule["patterns"]
                if len(pats)!=len(params): grounds.append(ground("rule-head-arity",["rule-head",f,r],expected=len(params),observed=len(pats)))
                vars=set()
                for j,p in enumerate(pats,1): pattern(p,f,r,j,0,vars)
                walk(rule["body"],f,[f+".r"+str(r)+"."+v for v in vars],active)
                if len(pats)==len(params) and len(vars)==len(pats) and all(p["op"]=="var" for p in pats):
                    active=False
    if set(d["grant"])!={"W","C"}: grounds.append(ground("missing-required-grant",["export",d["export"]]))
    def selection_kind(target):
        f,o,v=target
        if f not in sites: return "unknown"
        if f==entry and o=="entry": return "priced"
        if o=="entry": return "structural"
        op=sites[f].get(o)
        if op is None: return "unknown"
        return "priced" if op in PRICED else "structural"
    if observer=="linked-exact":
        if d["selection"][2]==0: grounds.append(ground("visit-zero",["selection",d["selection"]]))
        k=selection_kind(d["selection"])
        if k=="unknown": grounds.append(ground("unknown-occurrence",["selection",d["selection"]]))
        elif k=="structural": grounds.append(ground("structural-selection",["selection",d["selection"]]))
    s=d["schedule"]
    if s!="no-external-interruption":
        if set(s)!={"selection","after","cause"} or s["after"] not in ("before-quote","hold","commit") or s["selection"][2]<=0 or selection_kind(s["selection"])!="priced":
            err("schedule-contract")
    if doc: return {"kind":"document","reasons":doc,"exit_model":2}
    if len(grounds)>1: return {"kind":"multi","count":len(grounds),"grounds":grounds,"exit_model":2}
    if grounds: return {"kind":"pre-entry","ground":grounds[0],"exit_model":0}
    # B14: recursively enumerate live call targets; screen only specified primitive positions.
    reached={entry}; seen=set()
    while reached-seen:
        f=sorted(reached-seen)[0]; seen.add(f)
        reached.update(n["target"] for n in live[f] if n["op"]=="call")
    def peel(n):
        while n["op"]=="let": n=n["body"]
        return n["op"]
    for f in sorted(reached):
        for n in live[f]:
            op=n["op"]
            args=([n["left"],n["left"] if n.get("repeat") else n["right"]]
                  if op=="prim" else [n["subject"],n["index"]] if op=="get"
                  else [n["subject"]] if op=="length" else [])
            if any(peel(a)=="analysis" for a in args):
                return {"kind":"B14","site":[f,n["id"]],"exit_model":2}
    return {"kind":"admitted","exit_model":None}
