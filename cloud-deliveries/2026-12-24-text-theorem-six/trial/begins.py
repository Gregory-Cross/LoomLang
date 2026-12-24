"""begins.py : is it a run, a report or a refusal? Offers sent to a fixed image, against a model written from the page: no document error, then the grounds counted, then the screen."""
import itertools,lzma,time; from two import *; t0=time.time()
OBS=("ordinary","linked-exact"); base=four(dict(text_docs())["sum"]); WORDS='kind pre-entry, kind public-projection {report}'; QUOTES='"kind":"public-projection"'
def at(*path):
    v=path[-1]
    def f(o):
        for p in path[:-2]: o=o[p]
        o[path[-2]]=v
    return f
def drop(*path):
    def f(o):
        for p in path[:-1]: o=o[p]
        o.pop(path[-1],None)
    return f
def both(*fs):
    def f(o):
        for g in fs: g(o)
    return f
sch=lambda at_,after="hold",cause="planned":at("context","schedule",dict(selection=at_,after=after,cause=cause))
beyond=["case","option",2,2,"zero"]
# name: (change, ground with these observers, what it touches). Two changes of one member aren't combined.
G={"unknown site":(at("selection",["sum","nosuch",1]),(1,),"sel"),"unknown definition":(at("selection",["nosuch","entry",1]),(1,),"sel"),"a site without an event":(at("selection",["sum","look",1]),(1,),"sel"),
 "the entry of a called definition":(at("selection",["sum","entry",1]),(1,),"sel"),"visit 0":(at("selection",["sum","dec",0]),(1,),"sel"),
 "no W":(drop("grant","W"),(0,1),"grant"),"no C":(drop("grant","C"),(0,1),"grant"),"neither":(at("grant",{}),(0,1),"grant"),"handle not admitted":(at("offered",["zz"]),(0,1),"handle"),
 "an input beyond its choice":(at("pool","input",beyond),(0,1),"input"),"a literal beyond its choice":(at("pool","one",["case","option",2,7,"zero"]),(0,1),"zero"),"a listed constant beyond its choice":(both(at("pool","bad",["case","truth",2,2,"zero"]),at("builtin_pool",["bad"])),(0,1),"builtin")}
TWO={"a literal beyond its choice, at two sites":(at("pool","zero",["case","option",2,7,"input"]),(0,1),"zero"),"visit 0 and an unknown site":(at("selection",["sum","nosuch",0]),(1,),"sel")}
E={"digest":at("subject","0"*64),"digest, one letter":at("subject","190d1140967d72151103cbed3a31aa762257ce3e16bdd0f9b05736e5be66d9d7"),"profile a3b-pair":at("context","descriptors","profile","a3b-pair"),"profile a1-add-pair":at("context","descriptors","profile","a1-add-pair"),
 "canonical":at("context","descriptors","canonical","K1"),"hash":at("context","descriptors","hash","H1"),"export":at("context","export","c"),"scope":at("context","scope","other"),"observer":at("observer","both"),"format":at("format","M1-offer-1"),
 "declarations":at("declarations",[["colour",3]]),"plan at visit 0":sch(["sum","dec",0]),"plan at an unknown site":sch(["sum","nosuch",1]),"plan at a choice":sch(["sum","look",1]),"plan of another kind":sch(["sum","dec",1],"after-hold"),"schedule in words":at("context","schedule","none"),
 "a literal isn't in the pool":drop("pool","one"),"a handle names nothing":at("admissions",{"h":"nothing"}),"a slot names nothing":at("pool","input",["tuple",["nothing"]]),"a pool entry holds itself":at("pool","input",["tuple",["input"]]),"two labels for one value":at("pool","again",5),
 "one more member":at("extra",1),"batch with quotation marks":at("batch",QUOTES),"start with a line break":at("start","a\nb"),"no observer":drop("observer"),"W below 0":at("grant","W",-1),"W with a point":at("grant","W",1.5),"W in quotes":at("grant","W","1000"),"no pool":drop("pool"),"a listed label isn't there":at("builtin_pool",["nothing"])}
H={"batch with the words":at("batch",WORDS),"start with the words":at("start",WORDS),"plan's cause with the words":sch(["sum","dec",1],"hold",WORDS),"cause pre-entry":sch(["sum","dec",1],"commit","pre-entry"),"a plan that isn't met":sch(["sum","dec",99]),"plan at the first event":sch(["main","entry",1],"before-quote"),
 "W 0":at("grant","W",0),"C 0":at("grant","C",0),"W 0 and C 0":at("grant",{"W":0,"C":0}),"W beyond 64 bits":at("grant","W",10**40),"program named so":at("context","program",WORDS),"admission_map named so":at("context","admission_map",WORDS),"build named so":at("context","build",WORDS),"input is a tuple":at("pool","input",["tuple",["one","zero"]]),
 "a selection never met":at("selection",["sum","dec",77]),"selection of a visit beyond 64 bits":at("selection",["sum","dec",10**30])}
def wire(o): return (json.dumps(o,separators=(",",":"),ensure_ascii=False)+"\n").encode()
def send(f,b):
    r,w=os.pipe(); a,c=os.pipe(); p=subprocess.run([str(f)],input=b,capture_output=True,pass_fds=(w,c),env=dict(LOOM_M1_READY=str(w),LOOM_M2_LIVE=str(c),LOOM_M2_CHALLENGE="0"*32),timeout=60)
    for x in (r,w,a,c): os.close(x)
    return p
def kind(l):
    try: return json.loads(l).get("kind")
    except ValueError: return "no JSON"
def shape(out,code):
    """what a user can say from the output and the exit alone: the last line decides"""
    l=out.split(b"\n")[:-1]
    if code: return "exit %d"%code
    if len(l)==1 and kind(l[0])=="pre-entry": return "report"
    if len(l)>=2 and kind(l[-1])=="public-projection" and all(kind(x)!="pre-entry" and kind(x)!="public-projection" for x in l[:-1]): return "run"
    return "NEITHER"
def main(f,plant=False):
    n=bad=0; table=collections.Counter(); first=[]; told=collections.defaultdict(dict)
    def one(name,changes,want,o):
        nonlocal n,bad
        d=json.loads(a1_emit.prepare(raw(base),OBS[o])[1])
        for c in changes: c(d)
        p=send(f,wire(d)); s=shape(p.stdout,p.returncode); n+=1; table[want+" -> "+s]+=1
        ok=s==want and (s in ("run","report") or not p.stdout); told[name][OBS[o]]=(p.returncode,p.stdout.count(b"\n"),kind(p.stdout.split(b"\n")[0]) if p.stdout else "-",kind(p.stdout.split(b"\n")[-2]) if p.stdout else "-")
        if not ok:
            bad+=1
            if len(first)<8: first.append((name,OBS[o],want,s,p.stderr.decode()[-100:]))
    # an input that isn't offered has no root, so its fault is no ground then
    def cnt(gs,o): return sum((2 if g in TWO else 1)*(o in X[g][1]) for g in gs if not (g=="an input beyond its choice" and "handle not admitted" in gs))
    def by(k): return "run" if not k else "report" if k==1 else "exit 2"
    X={**G,**TWO}
    for o in (0,1):
        one("nothing changed",[],"run",o); c=lambda g:(2 if g in TWO else 1)*(o in X[g][1])
        for g in X: one(g,[X[g][0]],by(c(g)),o)
        for a,b in itertools.combinations(X,2):
            if X[a][2]!=X[b][2]: one(a+" + "+b,[X[a][0],X[b][0]],by(cnt((a,b),o)),o)
        for a,b,d in itertools.combinations(G,3):
            if len({X[a][2],X[b][2],X[d][2]})==3: one("three",[X[a][0],X[b][0],X[d][0]],by(cnt((a,b,d),o)),o)
        for e in E:
            one(e,[E[e]],"exit 2",o)
            for g in ("no W","unknown site","handle not admitted"): one(e+" + "+g,[E[e],X[g][0]] if not (e.startswith("W ") and g=="no W") else [E[e]],"exit 2",o)
        for h in H:
            one(h,[H[h]],"run",o)
            for g in ("no C","visit 0","handle not admitted"):
                if not (("selection" in h and g=="visit 0") or (g=="no C" and "C 0" in h) ): one(h+" + "+g,[H[h],X[g][0]],by(c(g)),o)
    return n,bad,table,first,told
if __name__=="__main__":
    f=image(base,harness=False); n,bad,table,first,told=main(f)
    print("one image,",n,"offers, not as the model says:",bad); [print("  ",v,k) for k,v in sorted(table.items())]; [print("   ",x) for x in first]
    for k,v in told.items():
        if " + " not in k and k!="three": print("   %-42s"%k,"; ".join("%s: exit %d, %d lines, %s .. %s"%(o,*x) for o,x in v.items()))
    b=wire(json.loads(a1_emit.prepare(raw(base),"ordinary")[1])); q=collections.Counter()
    for c in (b"",b"{}\n",b[:-9],b+b"x",b+b,b"\xef\xbb\xbf"+b,b.replace(b'"W":1000',b'"W":01000'),b.replace(b'"W":1000',b'"W":1000,"W":1000'),b.replace(b'"one":1',b'"one":1,"one":2'),b.replace(b'"h":"input"',b'"h":"input","h":"one"')): p=send(f,c); q[shape(p.stdout,p.returncode)+(", nothing on standard output" if not p.stdout else ", OUTPUT")]+=1
    print("broken bytes:",dict(q))
    PLANTS=[("a missing grant is no ground",'if (!o->work || !o->construction) { ++grounds; cause="missing-required-grant"; }','if (!o->work || !o->construction) { ++grounds; cause="missing-required-grant"; if (strcmp(o->observer,"ordinary")) --grounds; }'),
      ("the selection counts with every observer",'if (!strcmp(o->observer,"linked-exact")) {\n        bool known','if (o->observer) {\n        bool known'),
      ("the digest isn't compared",'strcmp(o->subject_sha256,im->subject) || strcmp(o->profile','strcmp(o->profile'),
      ("two grounds are reported as one","if (grounds>1) {","if (grounds>2) {"),
      ("a grant of no work is reported",'if (!o->work || !o->construction) {','if (!o->work || !o->construction || !strcmp(o->work,"0")) {'),("two lines of a report","if (grounds) status=a1_report(&r,cause)?M1_REPORT:M1_INCOMPLETE;","if (grounds) { a1_report(&r,cause); status=a1_report(&r,cause)?M1_REPORT:M1_INCOMPLETE; }")]
    for w,a,c in PLANTS:
        x=main(image(base,harness=False,edits=[("m1_runtime.c",a,c)])); print("planted:",w,"->",x[1],"not as the model says",x[3][:1])
    # all frozen records with exit 0
    T=S/"e4/compiler/m2/editions/E4/tests"; ex={(a,b):int(c) for a,b,c,_,_ in (l.split("\t") for l in (T/"expected.tsv").read_text(encoding="utf-8").strip("\n").split("\n")[1:])}; k=collections.Counter()
    for n_,o,t in map(json.loads,lzma.open(T/"records.jsonl.xz","rt",encoding="utf-8")): k[shape(t.encode(),ex[n_,o])]+=1
    print("frozen records of the set:",dict(k),round(time.time()-t0,1),"s")
