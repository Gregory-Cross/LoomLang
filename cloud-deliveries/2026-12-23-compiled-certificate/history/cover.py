"""cover.py COPY CHECKER.py REPO_DOCS.jsonl PART PARTS : writer (production) and checker on every start; one row each on stdout."""
import sys,json,importlib.util,hashlib
sys.dont_write_bytecode=True;sys.setrecursionlimit(20000)
copy,ck,docs,part,parts=sys.argv[1:6]
sys.path.insert(0,copy+"/compiler/m2/machine");import a1_emit
s=importlib.util.spec_from_file_location("ck",ck);C=importlib.util.module_from_spec(s);s.loader.exec_module(C)
OPS={"local","literal","add","sub","tuple","length","get"}
def lacks(d):
    """every reason by itself, not only the checker's first"""
    r=[];D=d["program"].get("definitions",{});dc=d["context"]["descriptors"]
    if dc.get("profile")!="a3a-pair":r.append("profile "+str(dc.get("profile")))
    if len(D)!=1:r.append("more definitions than one")
    if any(type(b) is not dict or set(b)!={"parameters","root","sites"} for b in D.values()):r.append("rules or other body")
    if any(type(b) is dict and len(b.get("parameters",[0]))!=1 for b in D.values()):r.append("parameters not one")
    ops=set()
    for b in D.values():
        for x in (b.get("sites",{}) if type(b) is dict else {}).values():
            if type(x) is list and x:ops.add(str(x[1]) if x[0]=="prim" and len(x)>1 else str(x[0]))
    r+=["form "+o for o in sorted(ops-OPS)]
    if d.get("declarations"):r.append("declared choices")
    if any(type(v) is not int for v in d["pool"].values()):r.append("pool value not a number")
    elif len(set(d["pool"].values()))!=len(d["pool"]):r.append("pool value twice")
    if len(D)==1:
        n,b=next(iter(D.items()))
        if n!="d" or type(b) is dict and b.get("parameters") not in(["p"],None) and len(b["parameters"])==1:r.append("other name of definition or parameter")
        if type(b) is dict and any(not(k[0:1]=="n" and k[1:].isdigit()) for k in b.get("sites",{})):r.append("other names of sites")
    return r
for i,l in enumerate(open(docs)):
    if i%int(parts)!=int(part):continue
    row=json.loads(l);d=row["doc"];o=dict(origin=row["origin"],profile=d["context"]["descriptors"]["profile"],i=i)
    try:
        t,meta=a1_emit.emit(a1_emit.written(d),"production");o["text"]=hashlib.sha256(t).hexdigest();o["report_only"]=b"const image *a1_image" in t and b"if(!a1_step(" not in t
        ok,why=C.check(d,t);o.update(ok=ok,why=why)
    except ValueError as e:o["refused"]=str(e)
    except Exception as e:o["refused"]="CRASH "+repr(e)[:200]
    try:o["lacks"]=lacks(d)
    except Exception as e:o["lacks"]=["odd "+repr(e)[:80]]
    print(json.dumps(o))
