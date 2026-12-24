"""The three readers' first programs, unchanged, on lists of my own, against plain Python."""
import json,random,subprocess,sys,copy
S=sys.argv[1]; exe=S+"/img/base/evaluator"
def ask(d):
    b=json.dumps(d).encode(); p=subprocess.run([exe,d["batch"]+"/"+d["start"],"ordinary","program-stdin",str(len(b))],input=b,capture_output=True); 
    return json.loads(p.stdout.splitlines()[-1])["projection"].get("result") if p.returncode==0 and p.stdout else (p.returncode,p.stderr[:200])
def put(d,v):
    pool=d["pool"]; seen={}
    def key(k):
        e=pool[k]; return e if type(e) is int else (e[0],*map(str,e[1:])) if e[0]=="case" else tuple(key(x) for x in e[1])
    for k in pool: seen[key(k)]=k
    def go(v):
        if v in seen: return seen[v]
        e=v if type(v) is int else ["tuple",[go(x) for x in v]]; n="z%d"%len(pool); pool[n]=e; seen[v]=n; return n
    return go(v)
first=lambda x:x[0].index(x[1]) if x[1] in x[0] else len(x[0])
diff=lambda l:max([abs(a-b) for a,b in zip(l,l[1:])],default=0); pal=lambda l:int(l==l[::-1])
for i,f in ((1,first),(2,diff),(3,pal)):
    r=random.Random(i); ok=0; bad=[]
    for j in range(60):
        l=tuple(r.choice([r.randrange(4),r.randrange(1000)]) for _ in range(r.randrange(0,12)))
        if i==3 and r.random()<.6: l=l+l[::-1][r.randrange(2):]
        x=(l,r.choice(l) if l and r.random()<.7 else r.randrange(5)) if i==1 else l
        d=json.load(open(S+"/rd/%d/first.json"%i)); k=list(d["admissions"])[0]; d["admissions"][k]=put(d,x); d["grant"]=dict(W=10**6,C=10**5)
        g=ask(d); ok+=g==f(x); g==f(x) or bad.append((x,g))
    print("reader",i,ok,"of 60",bad[:2])
