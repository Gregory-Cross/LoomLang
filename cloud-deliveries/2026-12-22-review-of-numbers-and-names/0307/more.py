"""python3 -B more.py REF NEWREF SHARED DELIVERY E3FOLDER
1. The ledger's digests for the 200 starts of edition 3: OLD from REF, new record from NEWREF, both observers.
2. ready-visit: .stdout against REF, .expected against NEWREF, visits of f.t, and what differs between the two files.
3. Which members of the 40 expected records change a NAME (not only lose `interned`), by path class."""
import sys,json,hashlib,collections,re
from pathlib import Path
REF,NEW,SH,D,E=sys.argv[1:6]; sys.path.insert(0,SH); import ref
sha=lambda b:hashlib.sha256(b).hexdigest(); D=Path(D)
led={}
for f in sorted(D.glob("RUN-LEDGER-*.jsonl")):
    for l in open(f): r=json.loads(l); led[r["input_sha256"],r["observer"]]=r
c=collections.Counter(); left=[]
for p in sorted(Path(E).rglob("*.json")):
    if p.parent.name not in("mixed","derived","gaps","prices"): continue
    b=p.read_bytes(); b=b if b.endswith(b"\n") else b+b"\n"
    for o in("ordinary","linked-exact"):
        r=led.get((sha(b),o))
        if not r: c["not in the ledger"]+=1; continue
        x,y=ref.run(REF,b,o),ref.run(NEW,b,o)
        if r["status"]=="diagnostic": c["diagnostic, both same"]+= x==y and x[0]==2; continue
        c["old digest equal"]+=sha(x[1])==r["stdout_sha256"]; ok=sha(y[1])==r["new_sha256"]; c["new digest equal"]+=ok
        if not ok: left.append((p.name,o))
print("edition 3:",dict(c),"different:",left)
c=collections.Counter()
for e in json.load(open(D/"EXPECTED-INDEX.json")):
    m=e["start_bytes"]; b=(D/m["file"]).read_bytes()[m["offset"]:m["offset"]+m["bytes"]]
    r=led.get((sha(b),"ordinary"))
    if r: c["old equal"]+=sha(ref.run(REF,b,"ordinary")[1])==r["stdout_sha256"]; c["new equal"]+=sha(ref.run(NEW,b,"ordinary")[1])==r["new_sha256"]
    else: c["not in the ledger"]+=1
print("the 40 under ordinary, ledger digests:",dict(c))
def d(a,b,p=()):
    if isinstance(a,dict) and isinstance(b,dict):
        for k in sorted(set(a)|set(b)):
            if k in a and k in b: yield from d(a[k],b[k],p+(k,))
            else: yield p+(k,)
    elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b) and not(len(a)==2 and a[0]=="formed"):
        for i,(x,y) in enumerate(zip(a,b)): yield from d(x,y,p+("*",))
    elif a!=b: yield p
def lines(b): return [json.loads(l) for l in b.splitlines()]
for i in range(4):
    s=(D/f"ready-visit/ready-{i}.json").read_bytes()
    for o in("ordinary","linked-exact"):
        a=(D/f"ready-visit/ready-{i}-{o}.stdout").read_bytes(); x=(D/f"ready-visit/ready-{i}-{o}.expected").read_bytes()
        p,q=ref.run(REF,s,o)[1],ref.run(NEW,s,o)[1]; t=lines(p)
        print("ready",i,o,"stdout",a==p,"expected",x==q,"f.t",[(e["visit"],e["activation"]) for e in t if e.get("definition")=="f" and e.get("occurrence")=="t"],
          "changes",dict(collections.Counter(z[-1] for l,m in zip(t,lines(q)) for z in d(l,m))))
cls=collections.Counter(); starts=collections.defaultdict(set); other=set()
for e in json.load(open(D/"EXPECTED-INDEX.json")):
    g=lambda m:(D/m["file"]).read_bytes()[m["offset"]:m["offset"]+m["bytes"]]
    for l,m in zip(lines(g(e["old"])),lines(g(e["expected"]))):
        for z in d(l,m):
            if z[-1]=="interned": continue
            k=(l.get("transition") or l.get("event") or l["kind"])+": "+".".join(w for w in z if w!="*"); cls[k]+=1; starts[k].add(e["start"])
print("places where a name changes in the 40 (count, starts)")
for k,v in sorted(cls.items()): print("  %4d %2d %s"%(v,len(starts[k]),k))
