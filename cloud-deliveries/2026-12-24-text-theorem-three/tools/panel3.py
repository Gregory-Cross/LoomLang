"""Random programs of the kind with case_of: does `accepts` take the emitter's text? Does the image write the evaluator's record byte for byte?
Do the arrays, as GCC has them (dump.c), say what the characters say? usage: panel3.py TREE EVALUATOR OUT PROGRAMS IMAGES SEED"""
from image import *
import random, copy, collections, subprocess
from concurrent.futures import ThreadPoolExecutor
OUT,PROGRAMS,IMAGES,R=Path(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),random.Random(int(sys.argv[6]))
POOL={"k":3,"big one":2**70,"z":0,"e":["tuple",[]],"t":["tuple",["k","z","e"]],"c":["case","mark",5,2,"t"],"c4":["case","mark",5,4,"k"],"n0":["case","option",2,0,"e"],"s1":["case","option",2,1,"c"],"seven":7,"o2":["case","order",3,2,"e"]}
COUNT={"mark":5,"option":2,"Zed":1,"order":3,"truth":2,"never":0}
def program(n):
    names=[f"{a}{b}" for a in "abcxyz_" for b in ("","-1"," 2","_q","33")]+[f"n{i}" for i in range(400)]
    names.remove("x"); R.shuffle(names); sites=[]; used=set()
    def leaf(s,scope):
        if R.random()<.55: sites.append((s,["local",R.choice(scope)]))
        else: l=R.choice(list(POOL)+['k','seven','z']); used.add(l); sites.append((s,["literal",l]))
    def split(n,k):
        c=sorted(R.randrange(n+1) for _ in range(k-1)); return [b-a for a,b in zip([0]+c,c+[n])]
    def tree(n,scope,operand=False):
        s=names.pop()
        if n<=0: leaf(s,scope); return s
        f=R.choice(["let","prim","shared","tuple","get","length","case"]+["case_of"]*6)
        if operand and f in ("case_of","let"): f="tuple"      # the screen: no choice in last place of an operand
        n-=1
        if f=="let": a,b=split(n,2); x=tree(a,scope); sites.append((s,["let",x,tree(b,scope+["main."+s])]))
        elif f=="prim": a,b=split(n,2); x=tree(a,scope,1); sites.append((s,["prim",R.choice(["add","sub","compare"]),[x,tree(b,scope,1)]]))
        elif f=="shared": x=tree(n//2,scope,1); sites.append((s,["prim",R.choice(["add","sub","compare"]),[x,x]]))
        elif f=="tuple": k=R.randrange(4); sites.append((s,["tuple",[tree(m,scope) for m in split(n,k)] if k else []]))
        elif f=="get": a,b=split(n,2); x=tree(a,scope,1); sites.append((s,["get",x,tree(b,scope,1)]))
        elif f=="length": sites.append((s,["length",tree(n,scope,1)]))
        elif f=="case": c=R.choice([c for c in COUNT if COUNT[c]]); sites.append((s,["case",c,R.randrange(COUNT[c]),tree(n,scope)]))
        else:
            c=R.choice(list(COUNT)); k=R.randrange(COUNT[c]+1); alts=R.sample(range(COUNT[c]),k); other=k<COUNT[c] or R.random()<.3
            parts=split(n,1+k+other); a=tree(parts[0],scope)
            if COUNT[c] and R.random()<.8: q=names.pop(); sites.append((q,["case",c,R.choice(alts) if alts and R.random()<.75 else R.randrange(COUNT[c]),a])); a=q     # a subject that fits
            arms=[[j,tree(m,scope+[f"main.{s}.b{i}"])] for i,(j,m) in enumerate(zip(alts,parts[1:]))]
            sites.append((s,["case_of",a,c,arms,tree(parts[-1],scope) if other else None]))
        return s
    r=tree(n,["main.x"]); R.shuffle(sites)
    def close(l): return {l}|{x for y in (POOL[l][-1] if isinstance(POOL[l],list) and POOL[l][0]=="tuple" else [POOL[l][-1]] if isinstance(POOL[l],list) else []) for x in close(y)}
    used.add(i:=R.choice(list(POOL))); pool={l:POOL[l] for u in used for l in close(u)}
    s=start(dict(sites),r,pool=pool); s["declarations"]=[["mark",5],["never",0],["Zed",1]]
    s["selection"]=["main","entry",1]; del s["pool"]["input"]; s["admissions"]=dict(h=i); return s
FLAGS=["-I",str(TREE/"compiler/m2/runtime")]
import a1_offer
FLAGS+=[f for f in a1_offer.FLAGS if not str(f).startswith(("-W","-S","-o","-c","-f","-m"))]+["-DLOOM_A1","-DLOOM_A2","-DLOOM_A3"]
def arrays(name,t):
    """The columns of a choice, its arms and the places for subjects: as GCC has them, and as the characters say them."""
    (OUT/f"d{name}.c").write_text(t); exe=OUT/f"d{name}"
    subprocess.run(["gcc","-w","-c",*FLAGS,f'-DTEXT="{OUT}/d{name}.c"',"dumparms.c","-o",f"{exe}.o"],check=True)
    subprocess.run(["gcc",f"{exe}.o","-Wl,--unresolved-symbols=ignore-all","-o",str(exe)],check=True,capture_output=True)
    got=subprocess.run([str(exe)],capture_output=True,text=True).stdout
    import re
    lists={a:b for a,b in re.findall(r"static const (?:size_t|arm) (\w+)\[\]=\{(.*)\};",t)}; out=[]
    for i,l in enumerate(re.findall(r'^\{(".*)\},$',t,re.M)):
        c=l.split(","); arms=re.findall(r'\{(\d+),(\d+),"([^"]*)"\}',lists.get(c[18],""))
        out.append("|".join([str(i),str(int(c[3]=="ANALYSIS")),c[10],c[12],c[16],c[17],"".join(x+" " for x in lists.get(c[13],"").split(",") if x),"".join("/".join(a)+" " for a in arms)]))
    m=re.search(r",(\w+),(\d+),NULL,NULL,0\};",t); out.append(f"subjects {m[2]} {int(m[1]!='NULL')}")
    return got=="\n".join(out)+"\n"
def runs(s):
    e=evaluator(dict(s,grant=dict(W=10**9,C=10**9)))["ordinary"]
    last=[json.loads(l) for l in e[1].splitlines()]
    ev=[l for l in last if "committed_pair" in l]; w,c=ev[-1]["committed_pair"]
    for W,C in {(w,c),(w+5,c+5),(max(w-1,0),c),(w,max(c-1,0)),(1,0),(w//2,c),(w*3//4,c)}: yield dict(s,grant=dict(W=W,C=C))
    pick=[(l["definition"],l["occurrence"],l["visit"]) for l in ev if "visit" in l and "occurrence" in l]
    for after in ("before-quote","hold","commit"):
        for d,o,v in R.sample(pick,min(2,len(pick))):
            t=copy.deepcopy(s); t["context"]["schedule"]=dict(selection=[d,o,v],after=after,cause=R.choice(["host","stack guard"])); yield dict(t,grant=dict(W=w,C=c))
if __name__=="__main__":
    OUT.mkdir(exist_ok=True)
    made=[program(i%26) for i in range(PROGRAMS)]
    with ThreadPoolExecutor(4) as e: texts=list(e.map(text,made))
    for i,(s,t) in enumerate(zip(made,texts)): (OUT/f"{i}.json").write_bytes(raw(s)); (OUT/f"{i}.c").write_text(t)
    (OUT/"list").write_text("".join(f"{OUT}/{i}.json {OUT}/{i}.c\n" for i in range(len(made))))
    print("programs:",len(made),"with a choice:",sum("ANALYSIS" in t for t in texts),"with paths in paths:",sum("\nif(b==0) {\nif(!a1_enter" in t for t in texts),"longest text:",max(map(len,texts)))
    def judge(item):
        name,s=item; docs=list(runs(s)); prog=compiled.build("panel "+name,docs[0],"production",[]); bad=[] if arrays(name,text(s)) else [(name,'the arrays in C differ',0,0,0,'')]; ends=[]
        for x in docs:
            for o in run.OBSERVERS:
                got=compiled.child(prog,compiled.emit.prepare(raw(x),o)[1]); want=run.ask_evaluator(EVALUATOR,raw(x),o)
                last=json.loads(want[1].splitlines()[-1])["projection"]; ends.append("return" if "result" in last else last["stop"].get("cause",last["stop"].get("axis")))
                if got!=want: bad.append((name,x["grant"],x["context"]["schedule"],o,got[0],got[2][:80]))
        return docs,bad,ends
    chosen=[(f"r{i}",s) for i,s in enumerate(made[12:12+IMAGES])]
    if chosen:
        with ThreadPoolExecutor(4) as e: rs=list(e.map(judge,chosen))
        print("images:",len(chosen),"runs:",sum(len(r[2]) for r in rs),"with another record than the evaluator's:",sum(len(r[1]) for r in rs))
        print("ends:",dict(collections.Counter(x for r in rs for x in r[2])))
        for r in rs:
            for b in r[1][:2]: print("  ",b)
        (OUT/"starts.jsonl").write_bytes(b"".join(raw(d) for r in rs for d in r[0]))
