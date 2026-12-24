"""rules.py shelf|set|own|grants|plans|limits : a1_match against the matcher of trial.c, and the number of its lines"""
import sys,time,hashlib; from two import *; import two as T
sys.path.insert(0,str(S/"e4/examples"))
N=sys.argv[1]; CC=os.environ.get("CC","gcc"); OPT=os.environ.get("OPT",""); t0=time.time(); s=Sum(); wrong=[]; lines=0; frozen=collections.Counter()
def matches(z): return sum(n for a,k,n,b in z.trial["t"] if a=="10 match" and not k.startswith("below"))
def go(name,d,depth=64,observer="ordinary",f=None,want=None):
    global lines
    plain="cell frame[" not in bundle(d,depth)["program.c"].decode() if f is None else False # a program that can only report has no functions
    f=f or image(d,depth,CC,OPT,harness=not plain); z=run(f,d,observer); s.add([name,depth],z)
    if z.trial:
        k=sum(1 for l in z.out.splitlines() if b'"transition":"rule-selection"' in l and b'"selection":"matched"' in l); lines+=k
        if k!=matches(z): wrong.append([name,"lines",k,matches(z)])
    if want is not None: frozen["equal" if (z.exit,hashlib.sha256(z.out).hexdigest())==want else "other, exit %d"%z.exit]+=1
    return z
def shelf():
    import run as R
    cat={r["name"]:r for r in json.loads((S/"e4/examples/catalogue.json").read_text())}
    for n in sorted(cat):
        if n[:2] not in ("05","10","12"): continue
        p=S/"e4/examples"/n
        for i in sorted(p.glob("input-*.json")):
            yield n[:2]+i.stem[-2:],json.loads(R.make_start(json.loads((p/"program.json").read_bytes()),cat[n]["kind"],json.loads(i.read_bytes()),"a4-pair")[1])
def pinned():
    E=S/"e4/compiler/m2/editions/E4/tests"; names={l.split("\t")[-1]:l.split("\t")[0] for l in (E/"SET.tsv").read_text(encoding="utf-8").strip("\n").split("\n")[1:]}
    exp={(a,b):(int(c),e) for a,b,c,_,e in (l.split("\t") for l in (E/"expected.tsv").read_text().splitlines()[1:])}
    for l in (E/"starts.jsonl").read_bytes().split(b"\n")[:-1]:
        n=names[hashlib.sha256(l+b"\n").hexdigest()]
        if b'"rules"' in l: yield n,json.loads(l),exp
def value(d,x):
    """another input: x = "n" none, ("s",x) some, or a number"""
    d=copy.deepcopy(d); p=d["pool"]; del p["input"]
    def put(x):
        v=x if type(x) is int else ["case","option",2,0,put("e")] if x=="n" else ["tuple",[]] if x=="e" else ["case",*x[1:4],put(x[4])] if x[0]=="c" else ["case","option",2,1,put(x[1])]
        for k,w in p.items():
            if w==v: return k
        k="i%d"%len(p); p[k]=v; return k
    d["admissions"]={"h":put(x)}; return d
# heads: two parameters, two constructors deep in both, no variable at all, a variable after a place without one, a definition whose every body jumps
mix=doc(dict(main=D("x","r",r=["call","m",["a","b"]],a=L("main.x"),b=L("main.x")),
  m=DR("p q",R("a",Con("option",0),Con("option",0)),R("b",Con("option",1,Con("option",0)),Con("option",1,Con("option",1,V("y")))),R("c",Con("option",1,Con("option",1,V("x"))),Con("option",1,V("y"))),R("e",Con("order",2,V("x")),V("y")),R("g",V("x"),V("y")),
     a=K("one"),b=L("m.r1.y"),c=["tuple",["c1","c2"]],c1=L("m.r2.x"),c2=L("m.r2.y"),e=["tuple",["e1","e2"]],e1=L("m.r3.x"),e2=L("m.r3.y"),g=["call","n",["g1","g2","g3"]],g1=L("m.r4.y"),g2=L("m.r4.x"),g3=K("one")),
  n=DR("a b c",R("f",V("u"),V("v"),V("w")),f=["tuple",["f1","f2","f3"]],f1=L("n.r0.w"),f2=L("n.r0.v"),f3=L("n.r0.u"))),
  dict(one=1),7,1000,1000)
VALUES=[0,1,2,3,7,"e","n",("s",0),("s","e"),("s","n"),("s",("s",7)),("s",("s","n")),("s",("s",("s","n"))),("c","order",3,2,5),("c","order",3,1,"n"),("c","truth",2,1,"e"),("c","truth",2,0,"n"),("s",("c","order",3,2,5)),("c","option",2,0,7),("s",("c","option",2,0,7)),("c","option",2,0,"n")]
mine=[("two",T.two),("jump",T.jump),("mix",mix)]
def owns(): return ((n+repr(v),value(d,v)) for n,d in mine for v in VALUES)
if N=="shelf":
    for n,d in shelf(): go(n,d); go(n,d,3)
if N=="set":
    for n,d,exp in pinned():
        for o in ("ordinary","linked-exact"):
            try: go(n,d,64,o,want=exp[n,o])
            except ValueError as e: s.exits["not emitted: "+str(e)]+=1; break
        else:
          for w in (2,5,9,14,22): go(n,grant(d,w),64)
if N=="own":
    for n,d in owns():
        for q in (64,2): go(n,d,q)
if N=="grants":
    for n,d in owns():
        f=image(d,64,CC,OPT)
        for w in range(0,26): go(n+" W%d"%w,grant(d,w),64,f=f)
        for c in range(0,5): go(n+" C%d"%c,grant(d,None,c),64,f=f)
if N=="plans":
    for n,d in owns():
        f=image(d,64,CC,OPT)
        for F,x in d["program"]["definitions"].items():
            for o,e in x["sites"].items():
                if e[0] in ("let","case_of"): continue
                for v in (1,2):
                    for a in ("before-quote","hold","commit"): go("%s %s.%s %d %s"%(n,F,o,v,a),plan(d,[F,o,v],a),64,f=f)
if N=="limits":
    os.environ["TRIAL_SMALL"]="1"
    import resource,signal
    def tickets(n): return lambda t:re.sub(r"nodes,(\d+),\d+,loom_a1_tickets",r"nodes,\1,%d,loom_a1_tickets"%n,re.sub(r"loom_a1_tickets\[\d+\]","loom_a1_tickets[%d]"%n,t))
    seen=collections.Counter()
    for n,d in owns():
        full=run(image(d,64,CC,OPT,harness=False),d)
        for k in range(2,17):
            z=go(n,d,f=image(d,64,CC,OPT,text=tickets(k)))
            seen["tickets: exit %d, record %s"%(z.exit,"whole" if z.out==full.out else "broken off" if full.out.startswith(z.out) else "OTHER")]+=1
            if z.trial:
                for a,q,c,b in z.trial["t"]:
                    if q.startswith("below"): seen["tickets, "+q+" -> exit %d %s"%(z.exit,z.err)]+=c
        for k in (200,600,900,1200): # the search's line alone may have k bytes
            z=go(n,d,f=image(d,64,CC,OPT,edits=[("a1_rules.h",'out.limit=A1_RECORD_BYTES;','out.limit=%d;'%k)]))
            seen["line of %d bytes: exit %d %s, %s"%(k,z.exit,z.err[-1:],"whole" if z.out==full.out else "broken off" if full.out.startswith(z.out) else "OTHER")]+=1
        if full.exit: continue
        at=0 # a file that is full at the line of the search
        for l in full.out.splitlines(True):
            if b'"rule-selection"' in l:
                for cut in (at,at+len(l)//2):
                    def small(): signal.signal(signal.SIGXFSZ,signal.SIG_IGN); resource.setrlimit(resource.RLIMIT_FSIZE,(cut,cut))
                    r,w=os.pipe(); a,b=os.pipe(); p=HERE/"work"/"out"
                    with open(p,"wb") as h: q=subprocess.run([str(image(d,64,CC,OPT))],input=a1_emit.prepare(raw(d),"ordinary")[1],stdout=h,stderr=subprocess.PIPE,pass_fds=(w,b),preexec_fn=small,env=dict(LOOM_M1_READY=str(w),LOOM_M2_LIVE=str(b),LOOM_M2_CHALLENGE="0"*32))
                    for x in (r,w,a,b): os.close(x)
                    e=q.stderr.decode(); s.runs+=1; seen["output full at the line of the search: exit %d, below 0 seen %s, violations %d, file is the record's beginning %s"%(q.returncode,"below 0: transport" in e,e.count("VIOLATION"),full.out.startswith(p.read_bytes()))]+=1
            at+=len(l)
    for k,v in sorted(seen.items()): print("  ",v,k)
x=s.data(); x["frozen"]=dict(frozen); x["match_lines"]=lines; x["wrong"]=wrong
(HERE/"logs"/("rules-%s-%s%s.json"%(N,CC,OPT))).write_text(json.dumps(x))
print(N,CC,OPT,"runs",x["runs"],"violations",x["bad"],"checks",sum(c[2] for c in x["counts"]),"lines of a search",lines,"wrong",wrong[:3],"exits",x["exits"],"frozen",dict(frozen),round(time.time()-t0,1),"s")
for a,k,n,b in x["counts"]:
    if a.startswith("10"): print("  ",a,"|",k,"|",n,"| violations",b)
if x["first"]: print("  first",x["first"][:3])
