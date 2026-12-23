"""Bound for admitted plain E3 written trees, source extraction only.
No admission implementation; ordered children read, roots plain only.
Unknown syntax -> unknown. Root graph can overapproximate reachable calls.
"""
def extract(p):
    defs=p["definitions"]; out=[]
    if p["entry"] not in defs:raise ValueError("entry")
    for f,d in defs.items():
        if "rules" in d or "root" not in d:raise ValueError("rules not plain")
        sites=d["sites"]
        def walk(i,tail,path):
            if i in path or i not in sites:raise ValueError("non-tree")
            t=sites[i];k=t[0]
            sub=[]
            if k in ("literal","local") and len(t)==2:pass
            elif k=="call" and len(t)==3 and t[1] in defs and len(t[2])==len(defs[t[1]]["parameters"])>0:
                sub=[(x,False) for x in t[2]]
                out.append((f,i,t[1],int(not(tail and t[1]==f))))
            elif k=="let" and len(t)==3:sub=[(t[1],False),(t[2],tail)]
            elif k=="case_of" and len(t)==5:
                sub=[(t[1],False)]+[(b,tail) for _,b in t[3]]+([] if t[4] is None else [(t[4],tail)])
            elif k in ("tuple",) and len(t)==2:sub=[(x,False) for x in t[1]]
            elif k=="case" and len(t)==4:sub=[(t[3],False)]
            elif k=="prim" and len(t)==3 and t[1] in ("add","sub","compare") and len(t[2])==2:sub=[(x,False) for x in t[2]]
            elif k=="get" and len(t)==3:sub=[(x,False) for x in t[1:]]
            elif k=="length" and len(t)==2:sub=[(t[1],False)]
            else:raise ValueError("unsupported")
            for x,t in sub:walk(x,t,path|{i})
        walk(d["root"],True,set())
    return out
def bound(p):
    try:e=extract(p);remain=set(p["definitions"]);h={}
    except (ValueError,KeyError,TypeError,IndexError):return None
    while remain:
        ready=[f for f in remain if all(not w or g in h for a,_,g,w in e if a==f)]
        if not ready:return None
        for f in ready:
            h[f]=max([1]+[1+h[g] for a,_,g,w in e if a==f and w]);remain.remove(f)
    return h
def check(p,h):
    if not isinstance(h,dict):return False
    try:
        return set(h)==set(p["definitions"]) and all(type(v)==int and v>=1 for v in h.values()) and all(h[f]>=w+h[g] for f,_,g,w in extract(p))
    except (ValueError,KeyError,TypeError,IndexError):return False
