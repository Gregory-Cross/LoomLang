"""faultm.py : planted faults of a1_match and of the hand-over in hands.py's programs, and who sees them"""
import hands; from two import *
import importlib.util
H="a1_rules.h"; R="m1_runtime.c"
def V(d,v):
    import sys; sys.argv=["rules.py","none"]; import rules; return rules.value(d,v)
def rulesdocs():
    import sys; sys.argv=["rules.py","none"]; import rules
    return [(n+repr(v),rules.value(d,v)) for n,d in rules.mine for v in rules.VALUES]
M=[("the next rule",H,"    return (int)k;\n","    return k+1<s->alternative?(int)k+1:(int)k;\n"),
 ("the last rule that fits",H,"    if (k==s->alternative) {","    { size_t q=k; const pattern *hh=head; for (++q,hh+=n;q<s->alternative;++q,hh+=n) { for (j=0;j<n;++j) { b=f->cells[j].box; if (a1_fits(r,hh+j,j+1,&b,&depth,NULL)!=FITS) break; } if (j==n) { k=q; head=hh; } } }\n    if (k==s->alternative) {"),
 ("two variables exchanged",H,"        cell *to=f->cells+head[j].cell;\n","        cell *to=f->cells+head[j].cell; if (n==2 && head[0].name && head[1].name) to=f->cells+head[1-j].cell;\n"),
 ("the argument in place of its payload",H,"        (void)a1_fits(r,head+j,j+1,&b,&depth,NULL);\n",""),
 ("the alternative isn't compared",H,"if (b->tag.choice!=asked->choice || b->tag.number!=asked->number)","if (b->tag.choice!=asked->choice)"),
 ("the choice isn't compared",H,"if (b->tag.choice!=asked->choice || b->tag.number!=asked->number)","if (b->tag.number!=asked->number)"),
 ("con0 takes any payload",H,"return (*at)->kind==A1_TUPLE && !(*at)->arity?FITS:NOT_EMPTY;","return FITS;"),
 ("it costs a unit of work",H,"    return (int)k;\n","    ++r->spent.w; return (int)k;\n"),
 ("it counts a visit",H,"    return (int)k;\n","    ++r->im->visits[i]; return (int)k;\n"),
 ("the first argument is emptied",H,"    return (int)k;\n","    if (n>1) f->cells[1]=(cell){0};\n    return (int)k;\n"),
 ("the variable of the last place isn't filled",H,"        if (!head[j].name) continue;\n        b=f->cells[j].box;\n        (void)","        if (!head[j].name || (n>1 && j+1==n)) continue;\n        b=f->cells[j].box;\n        (void)"),
 ("no line",H,"    if (!a1_matched(r,f,i,k)) return -1;\n",""),
 ("a full table isn't noticed, and it gives up",H,'if (at==im->capacity) { fail(r,"ticket table"); return -1; }',"if (at==im->capacity) return -1;")]
unseen=0
def tell(what,docs_,**k):
    global unseen
    seen=collections.Counter(); ex=collections.Counter(); lines=0
    for n,d in docs_:
        try: z=run(image(d,**k),d)
        except subprocess.TimeoutExpired: ex["no end"]+=1; continue
        ex[z.exit]+=1
        for q in (z.trial["t"] if z.trial else []): seen[q[0]]+=q[3]
        if not z.trial:
            for l in z.bad: seen[l[10:].split(" [")[0]]+=1
    hit=[a for a,b in seen.items() if b]; unseen+=not hit; print(what,"|","; ".join(hit) or "NOT SEEN","| exits",dict(ex),flush=True)
D=rulesdocs()
for w,u,a,b in M:
    t=(lambda t:re.sub(r"nodes,(\d+),\d+,loom_a1_tickets",r"nodes,\1,3,loom_a1_tickets",re.sub(r"loom_a1_tickets\[\d+\]","loom_a1_tickets[3]",t))) if "full table" in w else None
    tell("match: "+w,D[1::2] if t is None else D[:3],edits=[(u,a,b)],text=t)
G=[(n,d) for n,d in hands.docs if n in ("inner","lets","mutual")]
for w,u,a,b in [
 ("two arguments exchanged",R,"        pass[j]=*from;\n        r->im->tickets[from->index].holder=pass+j;","        { size_t q=j<2 && s->arity>1?1-j:j; pass[q]=*from; r->im->tickets[from->index].holder=pass+q; }"),
 ("another origin",R,"    r->waiting=f->origin;\n","    r->waiting=(producer){i,r->im->visits[i],r->prefix};\n"),
 ("the caller's first cell is emptied",R,"    r->handed=i;\n","    r->handed=i; f->caller->cells[0]=(cell){0};\n"),
 ("the next frame one level deeper",R,"        r->handed=0;\n","        if (r->handed) ++f->level;\n        r->handed=0;\n"),
 ("the number of the frame before",R,"        r->handed=0;\n","        if (r->handed) --f->number;\n        r->handed=0;\n"),
 ("a place of the array changes between",R,"    r->handed=i;\n","    r->handed=i; pass[s->arity-1].index^=1;\n")]: tell("hand: "+w,G,edits=[(u,a,b)])
print(len(M)+6,"faults, not seen:",unseen)
