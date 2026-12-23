"""python3 -B lean_and_bytes.py REF NEWREF E3NAMES SHARED TMP [--expected DELIVERY] STARTS.jsonl...
Three witnesses for the record under the new naming of each start:
 P  whole record of the present evaluator (REF)
 N  whole record of the scratch build that never looks a value up (NEWREF)
 L  Lean's cut records: old, new, translated (new -> old, `translate` of LoomE3/Names/Translate.lean)
Checks, both observers: cut(P) = L.old; L.translated = L.old; cut(N) = L.new; and W: N with every ["formed",k] replaced by
the old name that Lean's translation gives to k, and `interned` put back from it, is P byte for byte.
With --expected the 40 records of the author take the place of N (linked-exact only).
Cut: place, price, balance, operand names, and what the event did to names; at the end every name on every path."""
import sys,json,subprocess,collections,hashlib
a=sys.argv[1:]; exp=None
if "--expected" in a: i=a.index("--expected"); exp=a[i+1]; del a[i:i+2]
REF,NEW,LEAN,SH,TMP=a[:5]; files=a[5:]; sys.path.insert(0,SH); import ref
def rows(b): return [json.loads(l) for l in b.splitlines()]
enc=lambda x:json.dumps(x,ensure_ascii=False,separators=(",",":"),sort_keys=True)
def frag(e,p): return next((f for f in e["fragments"] if f["phase"]==p),None)
def forms(e):
    if e["kind"]!="private-event" or "commit" not in e["terminal"]: return False
    s=frag(e,"Stage"); return e["event"] in("tuple","case") or "natural" in s or e["event"]=="compare" and "header" in s or e["event"]=="length" and s["route"]=="tuple"
def ops(e):
    if e["event"]=="entry": return [e["source"]["reference"]]
    if "operands" in e["source"]: return [o["reference"] for o in e["source"]["operands"]]
    if e["event"]=="call" and frag(e,"Quote"): return [p["reference"] for p in frag(e,"Quote")["prepayment"]]
    return []
def act(e):
    if e["event"] in("entry","call"): return dict(kind="entered")
    s=frag(e,"Stage")
    if not forms(e): return dict(kind="chose",name=s["reference"])
    h=s.get("header"); k=["natural",str(s["natural"] if "natural" in s else s["arity"])] if not h else ["tuple",s["slots"]] if h["kind"]=="tuple" else ["case",h["choice"],h["count"],h["alternative"],s["slots"][0]]
    r=dict(kind="formed",key=k,name=s["reference"])
    if "interned" in s: r["interned"]=s["interned"]
    return r
def walk(v,out):
    if len(v)==2 and isinstance(v[1],str): out.append([v[0],None]); return
    out.append([v[0],None])
    for w in (v[1] if len(v)==2 else [v[3]]): out.append([v[0],w[0]]); walk(w,out)
def cut(R):
    ev=[]; end=None
    for e in R:
        if e["kind"]!="private-event": continue
        pl=[e["definition"],e["occurrence"],e["visit"]]; t=e["terminal"]
        if "commit" in t: ev.append(dict(place=pl,price=e["event_debit"],after=e["settled"],operands=ops(e),act=act(e)))
        if "stop" in t: end=["interruption",pl,t["stop"]["outstanding_at_stop"]] if t["stop"]["phase"]=="HostStop" else ["cut",t["stop"]["axis"],pl,e["balances_before"],ops(e)]
    if end is None: end=["read",[[x["reference"],x.get("obtained_reference")] for x in R[-1]["private_projection_accesses"]]]
    return enc([ev,end])
def lcut(r):
    e=r["end"]
    if e[0] in("return","failure"):
        o=[]
        for v in ([e[1]] if e[0]=="return" else e[2]): walk(v,o)
        e=["read",o]
    return enc([r["events"],e])
def back(b,o):
    old=[x["act"] for x in o["translated"]["events"] if x["act"]["kind"]=="formed"]; m={k+1:x["name"] for k,x in enumerate(old)}
    def r(v):
        if isinstance(v,dict): return {k:r(w) for k,w in v.items()}
        if isinstance(v,list): return m[v[1]] if len(v)==2 and v[0]=="formed" and isinstance(v[1],int) else [r(w) for w in v]
        return v
    n=0; out=""
    for e in rows(b):
        x=r(e)
        if forms(e):
            for s in (frag(x,"Stage"),frag(x,"Commit")["publication"]): assert "interned" not in s; s["interned"]=old[n]["interned"]
            n+=1
        out+=enc(x)+"\n"
    return out.encode()
def verdicts(P,N,o):
    f=[]
    if cut(rows(P))!=lcut(o["old"]): f.append("P/L.old")
    if lcut(o["old"])!=lcut(o["translated"]): f.append("L.translated/L.old")
    if cut(rows(N))!=lcut(o["new"]): f.append("N/L.new")
    try:
        if back(N,o)!=P: f.append("W")
    except Exception as x: f.append("W "+repr(x)[:60])
    return f
docs=[]
if exp:
    for e in json.load(open(exp+"/EXPECTED-INDEX.json")):
        g=lambda m:open(exp+"/"+m["file"],"rb").read()[m["offset"]:m["offset"]+m["bytes"]]
        docs.append((g(e["start_bytes"]).strip(),{"linked-exact":g(e["expected"])}))
for f in files: docs+=[(l.strip(),None) for l in open(f,"rb") if l.strip()]
open(TMP,"wb").write(b"\n".join(d for d,_ in docs)+b"\n")
L=[json.loads(l) for l in subprocess.run([LEAN,TMP],capture_output=True,check=True).stdout.splitlines()]; assert len(L)==len(docs)
c=collections.Counter(); wrong=[]; faults=collections.Counter()
def alias(N,k):   # planted: the last name of an operand becomes that of another number
    R=rows(N)
    for e in reversed(R):
        if e["kind"]=="private-event" and forms(e) and frag(e,"Stage").get("slots"):
            s=frag(e,"Stage")["slots"]
            if s[-1][0]=="formed" and s[-1][1]>1: s[-1]=["formed",s[-1][1]-1]; return ("".join(enc(x)+"\n" for x in R)).encode()
def deep(N,k):    # planted: a name in a line between the events
    R=rows(N)
    for e in R:
        if e["kind"]=="private-structure":
            for key in("subject_reference","reference"):
                v=e.get(key)
                if v and v[0]=="formed": e[key]=["formed",v[1]+100]; return ("".join(enc(x)+"\n" for x in R)).encode()
for (d,given),o in zip(docs,L):
    for ob in (["linked-exact"] if given else ["ordinary","linked-exact"]):
        p=ref.run(REF,d,ob); n=(0,given[ob],"") if given else ref.run(NEW,d,ob); name=json.loads(d)["start"]
        if p[0] or b'"kind":"pre-entry"' in p[1]:
            c["refused before entry"]+=1
            if p!=n: wrong.append((name,ob,["refusal"]))
            continue
        c["records"]+=1; f=verdicts(p[1],n[1],o)
        if f: wrong.append((name,ob,f)); continue
        nn=[x["act"] for x in o["old"]["events"] if x["act"]["kind"]=="formed"]; c["formations"]+=len(nn); seen=set()
        for x in nn: c["  equal to one of the run"]+=x["interned"] and x["name"][0]=="formed"; c["  equal to one of the document"]+=x["interned"] and x["name"][0]!="formed"
        T=rows(p[1])[-1]["projection"]; c["end "+("failure" if "failure" in T else "stop "+next(iter(T["stop"])) if "stop" in T else "result")]+=1
        c["records whose bytes differ in more than `interned`"]+= n[1]!=p[1].replace(b'"interned":true,',b"").replace(b'"interned":false,',b"")
        for nm,h in(("alias",alias),("deep",deep)):
            if faults[nm]<200:
                q=h(n[1],0)
                if q and nm=="deep" and not verdicts(p[1],q,o) and "missed" not in faults: faults["missed"]=0; print("  planted fault not found:",name,ob)
                if q: faults[nm]+=1; faults[nm+" found"]+=bool(verdicts(p[1],q,o)); faults[nm+" found by Lean's cut"]+= "N/L.new" in verdicts(p[1],q,o)
print(len(docs),"starts,",len(wrong),"records with a difference"); 
for k,v in sorted(c.items()): print("  %7d %s"%(v,k))
print("  planted:",dict(faults))
for w in wrong[:8]: print("  DIFFERENCE",w)
sys.exit(bool(wrong))
