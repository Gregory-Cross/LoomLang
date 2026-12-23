"""python3 -B compare40.py REF NEWREF SHARED DELIVERY
REF: the present evaluator. NEWREF: the scratch build made by always_miss.py. SHARED: folder with ref.py. DELIVERY: the author's folder.
For each of the 40: index bindings; OLD = present record; NEWREF record = EXPECTED, byte for byte; every difference listed by path.
Then planted faults in the expected bytes, each of which must be found."""
import sys,json,hashlib,collections
REF,NEW,SH,D=sys.argv[1:5]; sys.path.insert(0,SH); import ref
sha=lambda b:hashlib.sha256(b).hexdigest()
def part(m):
    b=open(D+"/"+m["file"],"rb").read()[m["offset"]:m["offset"]+m["bytes"]]; assert sha(b)==m["sha256"],m; return b
def diff(a,b,p=()):
    if type(a)!=type(b): yield p,a,b
    elif isinstance(a,dict):
        for k in sorted(set(a)|set(b)):
            if k not in a or k not in b: yield p+(k,),a.get(k,"<absent>"),b.get(k,"<absent>")
            else: yield from diff(a[k],b[k],p+(k,))
    elif isinstance(a,list) and len(a)==len(b):
        for i,(x,y) in enumerate(zip(a,b)): yield from diff(x,y,p+(i,))
    elif a!=b: yield p,a,b
def rows(b): return [json.loads(l) for l in b.splitlines()]
def compare(name,x,y):
    if x==y: return []
    X,Y=rows(x),rows(y)
    d=[(i,)+t for i,(a,b) in enumerate(zip(X,Y)) for t in diff(a,b)]
    if len(X)!=len(Y): d.append(("lines",len(X),len(Y)))
    return d or [("format only",)]
idx=json.load(open(D+"/EXPECTED-INDEX.json")); bad=0; c=collections.Counter(); keep=[]
for e in idx:
    s,o,x=part(e["start_bytes"]),part(e["old"]),part(e["expected"])
    r=ref.run(REF,s,e["observer"]); n=ref.run(NEW,s,e["observer"])
    assert r[0]==0 and n[0]==0,(e["start"],r[2],n[2])
    if r[1]!=o: print("OLD differs",e["start"]); bad+=1
    d=compare(e["start"],n[1],x); keep.append((e,s,n[1],x))
    R=rows(n[1]); f=sum(1 for l in R if l["kind"]=="private-event" for g in l["fragments"] if g["phase"]=="Stage" and ("natural" in g or "header" in g or g.get("route")=="tuple"))
    oldn=len({json.dumps(g["reference"]) for l in rows(o) if l["kind"]=="private-event" for g in l["fragments"] if g["phase"]=="Stage" and "interned" in g})
    pj=R[-1].get("projection",{}); end=("failure" if "failure" in pj else "result" if "result" in pj else "stop-"+next(iter(pj.get("stop",{"?":0}))))
    c[end]+=1; c["formations"]+=f; c["equal seen again"]+=f-oldn
    print("%-22s %3d lines %2d formed %2d old names %-14s %s"%(e["start"],len(R),f,oldn,end,"equal" if not d else "%d DIFFERENCES %s"%(len(d),d[:3]))); bad+=bool(d)
print(len(idx),"starts,",bad,"with a difference;",dict(c))
# planted faults
def plant(x,how):
    R=rows(x); hit=[0]
    def walk(v,path=()):
        if isinstance(v,dict):
            for k,w in v.items():
                if how=="interned" and k=="publication" and isinstance(w,dict) and "slots" in w and not hit[0]: w["interned"]=False; hit[0]=1
                if how=="alias" and k in("reference","obtained_reference") and w==["formed",2] and not hit[0]: v[k]=["formed",1]; hit[0]=1
                if how=="structural" and path and k=="subject_reference" and isinstance(w,list) and w[0]=="formed" and not hit[0]: v[k]=["formed",w[1]+1]; hit[0]=1
                else: walk(v[k],path+(k,))
        elif isinstance(v,list):
            for w in v: walk(w,path+(0,))
    for l in R: walk(l)
    return ("".join(json.dumps(l,ensure_ascii=False,separators=(",",":"),sort_keys=True)+"\n" for l in R)).encode() if hit[0] else None
for how in ("interned","alias","structural"):
    t=[(e["start"],bool(compare(e["start"],n,p))) for e,s,n,x in keep for p in [plant(x,how)] if p]
    print("planted",how,"in",len(t),"records: found in",sum(f for _,f in t)); assert t and all(f for _,f in t)
t=[compare(e["start"],n,x[:-1]) for e,s,n,x in keep]; print("planted missing LF: found in",sum(map(bool,t)),"of",len(t))
sys.exit(bool(bad))
