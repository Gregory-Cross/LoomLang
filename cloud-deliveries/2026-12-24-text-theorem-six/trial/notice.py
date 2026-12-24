"""notice.py silent|wrong|tables|room : does the runtime notice? Images without the harness, the exit and the record beside those of the unchanged one."""
import sys,time; from two import *; t0=time.time(); N=sys.argv[1]
R="m1_runtime.c"
import edge
hands={r["name"]:r["start"] for r in json.loads((M2/"development/a1_hand.json").read_bytes())}
docs=dict([*((n,four(d)) for n,d in text_docs()),*((n,own(n)) for n in OWN),("two",two),("jump",jump),*((k,hands[k]) for k in ("pass-on","widens","hundred","waits") if k in hands),("three",json.loads((S/"e4/reference/lean/E4-text/texts/three.json").read_text()))])
docs["entry"]=dict(inputs("entry",docs["entry"]))[3] # its own input meets the limit of 64 frames
HEAD={"a1_open":"bool a1_open(run *r,activation *f,size_t site) {\n","a1_return":"bool a1_return(run *r,activation *f,size_t i) {\n","a1_jump":"bool a1_jump(run *r,activation *f,size_t i) {\n","a1_hand":"bool a1_hand(run *r,activation *f,size_t i,cell *pass) {\n",
 "a1_step":"bool a1_step(run *r,activation *f,size_t i) { ","a1_tail":"bool a1_tail(run *r,activation *f,size_t i) { ","a1_receive":"bool a1_receive(run *r,activation *f,size_t j,const cell *pass) {\n","a1_bind":"bool a1_bind(run *r,activation *f,size_t i) {\n",
 "a1_enter":"bool a1_enter(run *r,activation *f,size_t i) {\n","a1_select":"int a1_select(run *r,activation *f,size_t i) {\n","a1_match":"int a1_match(run *r,activation *f,size_t i) {\n","a1_release":"bool a1_release(run *r,activation *f,size_t i,bool cleanup) {\n","a1_move":"bool a1_move(run *r,activation *f,size_t i) {\n"}
if N=="tables": # near the limit of frames, and texts whose tables are reached to the last place
    deep=grant(dict(inputs("sum",docs["sum"]))[8],10**6,10**6); deep["pool"]["input"]=61; deep["admissions"]["h"]="input"; docs["sum-61"]=deep
    for n in edge.EDGE: docs[n]=doc(*edge.EDGE[n])
WHERE={"a1_enter":"a1_analysis.h","a1_select":"a1_analysis.h","a1_match":"a1_rules.h"}
full={n:run(image(d,harness=False),d) for n,d in docs.items()}; assert not any(z.exit for z in full.values()),[(n,z.exit) for n,z in full.items()]
seen=collections.defaultdict(collections.Counter); ex={}
def one(kind,n,**k):
    d=docs[n]; z=run(image(d,harness=False,**k),d); w=full[n]
    how="exit %s, %s"%(z.exit if z.exit>=0 else "none (killed)","record as before" if z.out==w.out else "record broken off" if w.out.startswith(z.out) else "ANOTHER RECORD")+(" | "+z.err[-1] if z.exit==2 else "")
    seen[kind][how]+=1; ex.setdefault((kind,how),n); return z
if N=="silent":
    for g,h in HEAD.items():
        for n in docs:
            for k in (1,2,3,7):
                no="-1" if h.startswith("int") else "false"
                one(g+" gives up once without a word",n,edits=[(WHERE.get(g,R),h,h+"    { static int once; if (++once==%d) return %s; }\n"%(k,no))])
if N=="wrong":
    W=[("a1_return: the value of its first argument's place instead",R,"cell *src=f->cells+i,*dst=f->caller->cells+s->dest;","cell *src=f->cells+(f->cells[0].box?0:i),*dst=f->caller->cells+s->dest;"),
     ("a1_return: into the cell before",R,"*dst=f->caller->cells+s->dest;","*dst=f->caller->cells+s->dest-1;"),
     ("a1_return: to the row of `call`, not of the one that waits",R,"s=r->im->nodes+A1_WAITING(f);","s=r->im->nodes+f->call;"),
     ("a1_return: origin with another visit",R,"    t->visit=f->origin.visit;\n    t->ordinal=f->origin.ordinal;","    t->visit=f->origin.visit+1;\n    t->ordinal=f->origin.ordinal;"),
     ("a1_return: origin with another ordinal",R,"    t->ordinal=f->origin.ordinal;","    t->ordinal=f->origin.ordinal+1;"),
     ("a1_return: takes a unit of work",R,"    t->site=f->origin.site;","    t->site=f->origin.site; ++r->spent.w;"),
     ("a1_jump: two arguments exchanged, tickets along",R,"cell *from=argument(r,f,s,j),*to=f->cells+j;","cell *from=argument(r,f,s,j),*to=f->cells+(j<2 && s->arity>1?1-j:j);"),
     ("a1_jump: the old number stays",R,"    f->number=r->activation;\n    f->bound=r->prefix;\n    return true;\n}\n#ifdef LOOM_A4","    f->bound=r->prefix;\n    return true;\n}\n#ifdef LOOM_A4"),
     ("a1_hand: two arguments exchanged, tickets along",R,"        pass[j]=*from;\n        r->im->tickets[from->index].holder=pass+j;","        { size_t q=j<2 && s->arity>1?1-j:j; pass[q]=*from; r->im->tickets[from->index].holder=pass+q; }"),
     ("a1_hand: the first argument twice",R,"        pass[j]=*from;\n","        pass[j]=j==1?pass[0]:*from;\n"),
     ("a1_hand: the origin of the call that is handed over",R,"    r->waiting=f->origin;\n","    r->waiting=(producer){i,r->im->visits[i],r->prefix};\n"),
     ("a1_hand: another call's row",R,"    r->handed=i;\n","    r->handed=i-1;\n"),
     ("a1_hand: no row, as if a value had been returned",R,"    r->handed=i;\n","    r->handed=0;\n"),
     ("a1_receive: the arguments exchanged",R,"    cell *dest=f->cells+j;\n","    cell *dest=f->cells+(j<2 && r->im->nodes[f->call].arity>1?1-j:j);\n"),
     ("a1_receive: the origin isn't taken over",R,"        if (r->handed) f->origin=r->waiting;\n",""),
     ("a1_open: a set too many is closed first",R,"    size_t k=im->nodes[site].arity;\n    if (k>im","    size_t k=im->nodes[site].arity;\n    if (r->depth) { --r->depth; r->used=im->sets[r->depth].offset; }\n    if (k>im"),
     ("a1_open: one place too few",R,"for (size_t j=0;j<k;++j) im->positions[r->used++]","for (size_t j=0;j+1<k;++j) im->positions[r->used++]"),
     ("a1_open: the row of another call",R,"*a=(argument_set){f->number,site,r->used};","*a=(argument_set){f->number,site-1,r->used};"),
     ("a1_match: the next rule",  "a1_rules.h","    return (int)k;\n","    return k+1<s->alternative?(int)k+1:(int)k;\n"),
     ("a1_match: two variables exchanged","a1_rules.h","        cell *to=f->cells+head[j].cell;\n","        cell *to=f->cells+head[j].cell; if (n==2 && head[0].name && head[1].name) to=f->cells+head[1-j].cell;\n"),
     ("a1_match: the argument in place of its payload","a1_rules.h","        (void)a1_fits(r,head+j,j+1,&b,&depth,NULL);\n",""),
     ("the text's tail call pays nothing",R,"    r->spent.w+=e->request.w; r->spent.c+=e->request.c;","    if (r->im->nodes[e->i].op!=CALL) r->spent.w+=e->request.w;\n    r->spent.c+=e->request.c;")]
    for what,u,a,b in W:
        for n in docs: one(what,n,edits=[(u,a,b)])
if N=="tables":
    def smaller(which,by):
        def f(t):
            m=re.search(r"nodes,\d+,(\d+),loom_a1_tickets,loom_a1_visits,&loom_a1_projection,(?:NULL|loom_a1_sets),(?:NULL|loom_a1_positions),(\d+),(\d+),written,\d+,0,4,declared,\d+,choices,\d+,spoiled,0,\{NULL,NULL\},\w+,(?:NULL|loom_a1_subjects),(\d+),",t); i=("tickets","sets","positions","subjects").index(which)+1; v=int(m[i])
            if v-by<1: raise LookupError
            t=t[:m.start(i)]+str(v-by)+t[m.end(i):]; a="loom_a1_%s[%d]"%(which,v); assert t.count(a)==1; return t.replace(a,"loom_a1_%s[%d]"%(which,v-by))
        return f
    for n in docs:
        for which in ("tickets","sets","positions","subjects"):
            last=None
            for by in [1,2,3,4,6,8,12,16,24,32,48,64,96,128,192,256,384,512,640,768,1024]: # and on, until it fails
                try: z=one(which+" smaller",n,text=smaller(which,by))
                except LookupError: break
                if z.exit: 
                    lo=last or 0
                    for q in range(lo+1,min(by,lo+12)):
                        one(which+" smaller",n,text=smaller(which,q))
                    break
                last=by
if N=="room":
    for n in docs:
        t=bundle(docs[n],64)["program.c"].decode()
        g=re.findall(r"cell pass\[(\d+)\];\na1_carry",t)
        if not g: continue
        for m in range(max(map(int,g))):
            f=lambda t,m=m: re.sub(r"cell pass\[(\d+)\];\na1_carry\(r,call,given,pass,\d+\)",lambda x:"cell pass[%d];\na1_carry(r,call,given,pass,%d)"%((max(1,min(m,int(x[1]))),)*2),t)
            if f(t)==t: continue
            for cc,o in (("gcc",""),("gcc","-O2"),("clang","-O2"),("gcc","-fno-stack-protector"),("gcc","-O2 -fno-stack-protector"),("clang","")): one("driver's array too small, %s%s"%(cc,o),n,text=f,cc=cc,opt=o)
for k,c in seen.items():
    print(k)
    for h,v in sorted(c.items()): print("    %4d  %s   (as in %s)"%(v,h,ex[k,h]))
print(N,sum(sum(c.values()) for c in seen.values()),"runs,",sum(v for c in seen.values() for h,v in c.items() if h.startswith("exit 0, ANOTHER")),"with exit 0 and another record,",sum(v for c in seen.values() for h,v in c.items() if h.startswith("exit 0, record broken")),"with exit 0 and a part of it,",round(time.time()-t0,1),"s")
