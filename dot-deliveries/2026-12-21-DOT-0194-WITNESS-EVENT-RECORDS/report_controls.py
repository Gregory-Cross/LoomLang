"""Separately derive the 26 isolated E3-d report examples from their offers.

Only post-syntax singleton grounds on the sealed deck, not a full parser,
decoder, or B14/admission classifier. No supposed event stream on a report.
"""
from collections import Counter

def report(o, obs):
    ds=o["program"]["definitions"]
    root=o["program"]["entry"]
    profile=o["context"]["descriptors"]["profile"]
    pool=o["pool"]
    built={"option":2,"order":3,"truth":2}
    cc=Counter(k for k,n in o["declarations"])
    resolved={**built,**{k:n for k,n in o["declarations"] if k not in built and cc[k]==1}}
    grounds=[]
    def add(category,cause,kind,lp,**kw):
        grounds.append({"category":category,"cause":cause,"detail":cause,
          "locus":{"kind":kind,**lp},"phase":"pre-entry",
          "subject":{"kind":"program","program":o["context"]["program"]},**kw})
    def adm(cause,kind,lp,**kw):
        add("admission",cause,kind,lp,**kw)
    if any(k not in o["grant"] for k in ("W","C")):
        add("configuration","missing-required-grant","export",{"export":o["context"]["export"]})
    d,n,v=o["selection"]
    if obs=="linked-exact":
        if v==0:
            add("configuration","visit-zero","selection",{"selection":o["selection"]})
        if d not in ds or (n!="entry" and n not in ds[d]["sites"]):
            add("configuration","unknown-occurrence","selection",{"selection":o["selection"]})
        elif (n=="entry" and d!=root) or (n!="entry" and ds[d]["sites"][n][0] in ("let","case_of")):
            adm("structural-selection","selection",{"selection":o["selection"]})
    if any(x not in o["admissions"] for x in o["offered"]):
        adm("unadmitted-handle","handle",{"admission_map":o["context"]["admission_map"],"offered":o["offered"]})
    seen=set()
    for pos,(k,_) in enumerate(o["declarations"]):
        if k in built:
            adm("built-in-choice-redeclared","declaration",{"declaration_position":pos},choice=k)
        elif k in seen:
            adm("duplicate-choice-declaration","declaration",{"declaration_position":pos},choice=k)
        seen.add(k)
    visits=0
    def walk(k,path,kind,lp):
        nonlocal visits
        visits+=1
        assert visits<=256 and len(path)<=16 and k not in path, "out of report-deck scope"
        v=pool[k]; path=[*path,k]
        if isinstance(v,list) and v[0]=="tuple":
            for w in v[1]:
                walk(w,path,kind,lp)
        elif isinstance(v,list) and v[0]=="case":
            nm,count,alt,w=v[1:]
            if cc[nm]<=1 and (nm not in resolved or resolved[nm]!=count):
                adm("choice-descriptor-outside-program",kind,lp,choice=nm,count=count,
                    alternative=alt,path=path,catalogue_reference=k)
            if not 0<=alt<count:
                adm("root-case-number-out-of-range",kind,lp,choice=nm,count=count,
                    alternative=alt,path=path,catalogue_reference=k)
            walk(w,path,kind,lp)
    for h in o["offered"]:
        if h in o["admissions"]:
            k=o["admissions"][h]
            walk(k,[],"input",{"handle":h,"reference":k})
    for k in o["builtin_pool"]:
        walk(k,[],"builtin",{"reference":k})
    for d,df in ds.items():
        for n,v in df["sites"].items():
            lp={"definition":d,"occurrence":n}
            if v[0]=="literal":
                walk(v[1],[],"literal",{**lp,"site":f"{d}.{n}","reference":v[1]})
            if v[0]=="case":
                nm,alt=v[1:3]
                if nm not in resolved and cc[nm]==0:
                    adm("undeclared-choice","constructor",lp,choice=nm,alternative=alt)
                if nm in resolved and not 0<=alt<resolved[nm]:
                    adm("case-number-out-of-range","constructor",lp,choice=nm,alternative=alt,count=resolved[nm])
            if v[0]=="case_of":
                nm=v[2]
                if profile=="a3a-pair":
                    add("profile","missing-operation-row","occurrence",lp,profile=profile,operation="analysis")
                if nm not in resolved and cc[nm]==0:
                    adm("undeclared-analysis-choice","occurrence",lp,choice=nm)
                ns=set()
                for pos,(alt,_) in enumerate(v[3]):
                    fields={"choice":nm,"alternative":alt,"position":pos}
                    if nm in resolved: fields["count"]=resolved[nm]
                    if alt in ns: adm("duplicate-branch-number","occurrence",lp,**fields)
                    ns.add(alt)
                    if nm in resolved and not 0<=alt<resolved[nm]:
                        adm("branch-number-out-of-range","occurrence",lp,**fields)
                if v[4] is None and nm in resolved and len({i for i in ns if 0<=i<resolved[nm]})!=resolved[nm]:
                    adm("incomplete-case-coverage","occurrence",lp)
        if "rules" not in df:
            continue
        if profile=="a3a-pair":
            add("profile","missing-operation-row","definition",{"definition":d},profile=profile,operation="rule-selection")
        if not df["rules"]:
            adm("empty-rule-definition","definition",{"definition":d})
        for rule,h in enumerate(df["rules"]):
            written=h["patterns"]
            lp={"definition":d,"rule":rule}
            if len(written)!=len(df["parameters"]):
                adm("rule-head-arity","rule-head",lp,expected=len(df["parameters"]),observed=len(written))
            vs=set()
            for position,p in enumerate(written,1):
                depth=0
                while p:
                    assert depth<=16
                    locus={**lp,"parameter_position":position,"payload_depth":depth}
                    if p[0]=="var":
                        if p[1] in vs:
                            adm("duplicate-pattern-variable","rule-head",locus,variable=p[1])
                        vs.add(p[1])
                        break
                    nm,alt,kids=p[1:]
                    if nm not in resolved and cc[nm]==0:
                        adm("undeclared-pattern-choice","rule-head",locus,choice=nm)
                    if nm in resolved and not 0<=alt<resolved[nm]:
                        adm("pattern-alternative-out-of-range","rule-head",locus,choice=nm,alternative=alt,count=resolved[nm])
                    p=kids[0] if kids else None
                    depth+=1
    assert len(grounds)==1, (o["start"], grounds)
    return {"batch":o["batch"],"start":o["start"],"observer":obs,
            "kind":"pre-entry","report":grounds[0]}
