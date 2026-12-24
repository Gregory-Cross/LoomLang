"""c_tokens.py CHECKER_DIR PART/N [NAME...]: changes each token and each line of small right texts of edition 4, as text only; prints every change that still gets a yes.
For a token: gone, twice, changed places with the next one, and up to 12 other words of its kind from the same text (numbers also +1, -1, 0).
For a line: gone, twice, moved to 6 other places. Nothing that was changed is compiled."""
import collections, json, re, sys, time
from pathlib import Path
S=Path(__file__).resolve().parent; sys.dont_write_bytecode=True
sys.path[:0]=[sys.argv[1],str(S/"ed4/compiler/m2/machine")]
import checker, cutter, a1_emit, functools, rule_reader
rule_reader.tokens=functools.lru_cache(None)(rule_reader.tokens)   # a pure function: only the time changes
OLD_CUT,_P=cutter.cut,re.compile(b"|".join(re.escape(x) for x in cutter._PUNCT)); _ANY=re.compile(rb"([ \t\v\f\r\n]*)(?:(%s)|(%s)|(%s)|(%s))"%(cutter._QUOTED.pattern,cutter._NUM.pattern,cutter._ID.pattern,_P.pattern))
def quick(raw):
    """cutter.cut by one expression, for texts without a comment; anything else goes to the delivered one."""
    if type(raw) is not bytes or not raw.isascii() or re.search(rb"[\0/\\]\s|/|\?\?|\r",raw): return OLD_CUT(raw)
    words,i,line=[],0,1
    while m:=_ANY.match(raw,i):
        b=m[1]; line+=b.count(b"\n"); v=raw[m.end(1):m.end()]; words.append(cutter.Word(b,v,line,m.end(1))); i=m.end()
    return (tuple(words),raw[i:]) if not raw[i:].strip() else OLD_CUT(raw)
cutter.cut=quick
part,of=map(int,sys.argv[2].split("/")); wanted=sys.argv[3:]
rows={r["name"]:r["start"] for r in json.loads((S/"ed4/compiler/m2/development/a1_hand.json").read_bytes())}
def seven(op,inner=None,x="in",y="two"):
    d=json.loads(json.dumps(rows["pass-on"])); d["program"]=dict(entry="d",definitions=dict(d=dict(parameters=["p"],root="r",sites=dict(r=["prim",op,["a","b"]],a=["local","d.p"],b=["literal",y])))); return d
STARTS=dict(rows,**{"op-"+o:seven(o) for o in "mul divmod shl shr and or xor".split()})
def kind(w):
    return "n" if w[0].isdigit() else "s" if w[0]=='"' else "i" if w[0].isalpha() or w[0]=="_" else "p"
def emit(d): return a1_emit.emit(a1_emit.written(d),"production")[0]
def variants(text):
    words,end=cutter.cut(text); v=[w.value for w in words]; b=[w.before for w in words]
    pool=collections.defaultdict(list)
    for w in dict.fromkeys(v): pool[kind(w.decode())].append(w)
    def put(i,j,new): return b"".join(x+y for x,y in zip(b[:i],v[:i]))+b[i]+new+b"".join(x+y for x,y in zip(b[j:],v[j:]))+end
    for i,w in enumerate(v):
        yield i,"gone",put(i,i+1,b" "); yield i,"twice",put(i,i+1,w+b" "+w)
        if i+1<len(v) and v[i+1]!=w: yield i,"swap",put(i,i+2,v[i+1]+b" "+w)
        k=kind(w.decode()); p=pool[k]; at=p.index(w); near=[p[(at+q)%len(p)] for q in (*range(1,7),*range(-6,0))]
        if k=="n" and w.isdigit(): near+=[str(int(w)+1).encode(),str(max(0,int(w)-1)).encode(),b"0"]
        for x in dict.fromkeys(near):
            if x!=w: yield i,"-> "+x.decode()[:40],put(i,i+1,x)
    lines=text.split(b"\n")
    for i,l in enumerate(lines):
        rest=lines[:i]+lines[i+1:]
        if l: yield -i,"line gone",b"\n".join(rest); yield -i,"line twice",b"\n".join(lines[:i]+[l]+lines[i:])
        for j in {max(0,i-1),max(0,i-3),i+1,i+3,len(lines)//2,len(lines)-2}:
            if j!=i and j<=len(rest) and l: yield -i,f"line to {j}",b"\n".join(rest[:j]+[l]+rest[j:])
if __name__=="__main__":
    names=wanted or list(STARTS); t0=time.time()
    for name in names:
        d=STARTS[name]; text=emit(d); ok,right=checker.examine(text,d); assert ok,(name,right)
        n=yes=0; seen=set()
        for q,(i,what,new) in enumerate(variants(text)):
            if q%of!=part or new==text: continue
            n+=1; m,_=checker.relation(new,d)
            if m is None: continue
            if cutter.values(new)==cutter.values(text) and new.split(b"static const image")[0].count(b"\n")>=2 and "line" not in what: continue
            ok,r=checker.examine(new,d); yes+=ok
            w=cutter.cut(text)[0]; line=(text.split(b"\n")[-i] if "line" in what else text.split(b"\n")[w[i].line-1]).decode()[:110]
            print(name,"STATIC+RECORD" if ok else "STATIC","same record" if r==right else "OTHER RECORD",what,"|",line,"|","" if "line" in what else w[i].value.decode()[:30],flush=True)
        print("##",name,part,"texts",n,"yes",yes,round(time.time()-t0),flush=True)
