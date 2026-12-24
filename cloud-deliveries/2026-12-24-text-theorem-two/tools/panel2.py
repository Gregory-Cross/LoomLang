"""Random programs of the larger kind: does `accepts` take the emitter's text? Does the image write the evaluator's record, byte for byte? Are
the tables, as GCC has them, those of the text (dump.c)? The starts go to OUT/starts.jsonl for checks/compare.py of E3.
usage: panel2.py TREE EVALUATOR OUT PROGRAMS IMAGES SEED"""
from image import *
from real import real
import random, copy, collections, subprocess
from concurrent.futures import ThreadPoolExecutor
OUT,PROGRAMS,IMAGES,R=Path(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),random.Random(int(sys.argv[6]))
POOL={"k":3,"big one":2**70,"z":0,"e":["tuple",[]],"t":["tuple",["k","z","e"]],"c":["case","mark",5,2,"t"]}
def program(n):
    names=[f"{a}{b}" for a in "abcxyz_" for b in ("","-1"," 2","_q","33")]+[f"n{i}" for i in range(100)]
    names.remove("x"); R.shuffle(names); sites=[]; used=set()
    def leaf(s,scope):
        if R.random()<.6: sites.append((s,["local",R.choice(scope)]))
        else: l=R.choice(list(POOL)); used.add(l); sites.append((s,["literal",l]))
    def split(n,k): 
        c=sorted(R.randrange(n+1) for _ in range(k-1)); return [b-a for a,b in zip([0]+c,c+[n])]
    def tree(n,scope):
        s=names.pop()
        if n<=0: leaf(s,scope); return s
        f=R.choice(["let","let","prim","prim","shared","tuple","get","get","length","case"]); n-=1
        if f=="let": a,b=split(n,2); x=tree(a,scope); sites.append((s,["let",x,tree(b,scope+["main."+s])]))
        elif f=="prim": a,b=split(n,2); x=tree(a,scope); sites.append((s,["prim",R.choice(["add","sub","compare"]),[x,tree(b,scope)]]))
        elif f=="shared": x=tree(n//2,scope); sites.append((s,["prim",R.choice(["add","sub","compare"]),[x,x]]))
        elif f=="tuple": k=R.randrange(4); sites.append((s,["tuple",[tree(m,scope) for m in split(n,k)] if k else []]))
        elif f=="get": a,b=split(n,2); x=tree(a,scope); sites.append((s,["get",x,tree(b,scope)]))
        elif f=="length": sites.append((s,["length",tree(n,scope)]))
        else: c,k=R.choice([("mark",5),("option",2),("Zed",1),("order",3)]); sites.append((s,["case",c,R.randrange(k),tree(n,scope)]))
        return s
    r=tree(n,["main.x"]); R.shuffle(sites)
    def close(l): return {l}|{x for y in (POOL[l][-1] if isinstance(POOL[l],list) and POOL[l][0]=="tuple" else [POOL[l][-1]] if isinstance(POOL[l],list) else []) for x in close(y)}
    pool={l:POOL[l] for u in used for l in close(u)}
    s=start(dict(sites),r,pool=pool); s["declarations"]=[["mark",5],["Zed",1]]
    s["selection"]=["main","entry",1]; s["pool"]["input"]=R.choice([1,5,2**64-1,10**40]); return s
def runs(s):
    last=[json.loads(l) for l in evaluator(dict(s,grant=dict(W=10**9,C=10**9)))["ordinary"][1].splitlines()]
    ev=[l for l in last if "committed_pair" in l]; w,c=ev[-1]["committed_pair"]; entry=s["program"]["entry"]
    for W,C in {(w,c),(w+5,c+5),(max(w-1,0),c),(w,max(c-1,0)),(1,0),(w//2,c),(w,c//2),(w*3//4,c)}: yield dict(s,grant=dict(W=W,C=C))
    pick=[(l["definition"],l["occurrence"],l["visit"]) for l in ev if "visit" in l and "occurrence" in l]
    for after in ("before-quote","hold","commit"):
        for d,o,v in R.sample(pick,min(3,len(pick))):
            t=copy.deepcopy(s); t["context"]["schedule"]=dict(selection=[d,o,v],after=after,cause="host"); yield dict(t,grant=dict(W=w,C=c))
def dumped(name,s):
    """The tables in C, against the same lines computed from the characters by an own small reader."""
    t=text(s); (OUT/f"d{name}.c").write_text(t); exe=OUT/f"d{name}"
    m2=TREE/"compiler/m2"
    p=subprocess.run(["gcc","-w","-c",*FLAGS,f'-DTEXT="{OUT}/d{name}.c"',"dump.c","-o",str(exe)+".o"],capture_output=True,text=True)
    if p.returncode: return "doesn't compile: "+p.stderr[:200]
    stub=OUT/"stub.c"
    p=subprocess.run(["gcc",str(exe)+".o","-Wl,--unresolved-symbols=ignore-all","-o",str(exe)],capture_output=True,text=True)
    if p.returncode: return "doesn't link: "+p.stderr[:200]
    return subprocess.run([str(exe)],capture_output=True,text=True).stdout
def expected(t):
    import re
    n=["ENTRY","LOCAL","LITERAL","CALL","LET","ADD","SUB","COMPARE","TUPLE","GET","LENGTH","CASE"]; nul=lambda x:"-" if x=="NULL" else x.strip('"')
    lists={a:b.split(",") for a,b in re.findall(r"static const size_t (\w+)\[\]=\{([\d,]*)\};",t)}; out=[]
    for i,l in enumerate(re.findall(r'^\{(".*)\},$',t,re.M)):
        o,s,lab,op,_,_,par,pos,d,_,ar,bi,de,args,_,bs,ch,al,_,_=l.split(",")
        out.append("|".join([nul(o),nul(s),nul(lab),str(n.index(op)),par,pos,nul(d),ar,bi,de,bs,ch,al,"".join(x+" " for x in lists.get(args,[])),lists["first"][i] if "first" in lists else str(i),"0"]))
    im=re.search(r"image program=\{(.*)\};",t).group(1).split(","); tab=lambda k:"".join(f"{a}/{b} " for a,b in re.findall(r'\{"([^"]*)","(\d+)"\}',re.search(k+r"\[\]=(.*);",t).group(1)))
    prof=im[1].strip('"').encode().decode("unicode_escape")
    w=lists["written"][:-1]
    out.append("|".join([nul(im[0]),prof,nul(im[2]),nul(im[3]),im[5],im[6],"".join(x+" " for x in w),"0","3",tab("declared"),tab("choices"),"0 0 0 0"]))
    return "\n".join(out)+"\n"
import a1_offer
FLAGS=[f for f in a1_offer.FLAGS if not str(f).startswith(("-W","-S","-o","-c","-f","-m"))]+["-I",str(TREE/"compiler/m2/runtime"),"-DLOOM_A1","-DLOOM_A2","-DLOOM_A3"]
if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    made=[program(i%14) for i in range(PROGRAMS)]
    with ThreadPoolExecutor(4) as e: texts=list(e.map(text,made))
    for i,(s,t) in enumerate(zip(made,texts)): (OUT/f"{i}.json").write_bytes(raw(s)); (OUT/f"{i}.c").write_text(t)
    (OUT/"list").write_text("".join(f"{OUT}/{i}.json {OUT}/{i}.c\n" for i in range(len(made))))
    chosen=[(n,s) for n,s in real.items()]+[(f"r{i}",s) for i,s in enumerate(made[13:13+IMAGES])]
    def judge(item):
        name,s=item; docs=list(runs(s)); program=compiled.build("panel "+name,docs[0],"production",[]); bad=[]; ends=[]
        d=dumped(name,s)
        if d!=expected(text(s)): bad.append((name,"tables",d[:300]))
        for x in docs:
            assert text(x)==text(docs[0])
            for o in run.OBSERVERS:
                got=compiled.child(program,compiled.emit.prepare(raw(x),o)[1]); want=run.ask_evaluator(EVALUATOR,raw(x),o)
                last=json.loads(want[1].splitlines()[-1]); last=last.get("projection") or {"stop":{"cause":"other: "+last.get("kind","?")+" "+str(last)[:300]}}; ends.append("return" if "result" in last else last["stop"].get("cause",last["stop"].get("axis")))
                if got!=want: bad.append((name,x["grant"],x["context"]["schedule"],o,got[0],got[2][:80]))
        return docs,bad,ends
    with ThreadPoolExecutor(4) as e: rs=list(e.map(judge,chosen))
    print("programs:",len(made),"images:",len(chosen),"runs:",sum(len(r[2]) for r in rs),"with another record than the evaluator's, or other tables:",sum(len(r[1]) for r in rs))
    print("ends:",dict(collections.Counter(x for r in rs for x in r[2])))
    for r in rs:
        for b in r[1][:2]: print("  ",b)
    (OUT/"starts.jsonl").write_bytes(b"".join(raw(d) for r in rs for d in r[0]))
