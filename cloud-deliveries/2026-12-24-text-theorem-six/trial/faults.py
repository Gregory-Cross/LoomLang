"""faults.py : each planted fault, and which sentences of the harness see it. A fault that no run shows is NOT SEEN."""
from lab import *
R = "m1_runtime.c"; P = "program"
def on(pattern, new, count=1):
    def f(t):
        t, n = re.subn(pattern, new, t, count=count); assert n, pattern; return t
    return f
F = [ # name, kind, what, documents
 ("return leaves the callee's cell full", R, "    t->origin=(producer){0}; /* for the caller the call has paid for it, whatever gave it in here */\n#endif\n    *src=(cell){0};\n", "    t->origin=(producer){0};\n#endif\n", ["sum", "nested"]),
 ("return puts the value a cell further", R, "*dst=f->caller->cells+s->dest;", "*dst=f->caller->cells+s->dest-1;", ["sum", "nested"]),
 ("jump moves argument 1 into parameter 0 too", R, "cell *from=argument(r,f,s,j),*to=f->cells+j;", "cell *from=argument(r,f,s,j),*to=f->cells+(j==1?0:j);", ["rotate", "mutual"]),
 ("jump swaps the first two arguments", R, "cell *from=argument(r,f,s,j),*to=f->cells+j;", "cell *from=argument(r,f,s,j),*to=f->cells+(j<2 && s->arity>1?1-j:j);", ["rotate", "mutual"]),
 ("jump leaves the last argument's cell full", R, "        t->activation=r->activation;\n        *from=(cell){0};\n", "        t->activation=r->activation;\n        if (j+1<s->arity) *from=(cell){0};\n", ["rotate", "loop"]),
 ("jump forgets to close its set", R, "    pop_set(r,false);\n    f->number=r->activation;", "    f->number=r->activation;", ["rotate"]),
 ("receive forgets the last cell", R, "    *dest=*pass;\n", "    if (!j) *dest=*pass;\n    else { static cell none; *dest=none; return true; }\n", ["rotate", "walk"]),
 ("receive empties the caller's array", R, "    *dest=*pass;\n", "    *dest=*pass; if (j==1) *(cell *)pass=(cell){0};\n", ["rotate", "walk"]),
 ("the block that calls doesn't empty a cell (text)", P, on(r"\nframe\[\d+\]=(pass\[\d+\]|\(cell\)\{0\});\nA1_GUARD\(stack_call", "\nA1_GUARD(stack_call"), None, ["sum", "walk"]),
 ("pass has two arguments in each other's place (text)", P, on(r"cell pass\[(\d+)\]=\{(frame\[\d+\]),(frame\[\d+\])", r"cell pass[\1]={\3,\2"), None, ["walk", "nested-jump"]),
 ("the callee's frame begins with a full cell (text)", P, on(r"(cell \*pass\) \{\ncell frame\[(\d+)\]=)\{0\};", r"\1{[\2-1]=*pass};"), None, ["sum"]),
 ("a paid call costs 2", R, "    r->latest=e->request;\n", "    r->latest=e->request; if (r->im->nodes[e->i].op==CALL) ++r->spent.w;\n", ["sum", "rotate"]),
 ("a paid call costs construction", R, "    r->latest=e->request;\n", "    r->latest=e->request; if (r->im->nodes[e->i].op==CALL) ++r->spent.c;\n", ["sum"]),
 ("a paid call clears its first argument's cell", R, "    ++r->prefix;\n    if (position)", "    if (r->im->nodes[e->i].op==CALL) f->cells[r->im->nodes[r->im->nodes[e->i].args[0]].dest]=(cell){0};\n    ++r->prefix;\n    if (position)", ["sum"]),
 ("close pops twice", R, "    pop_set(r,false);\n}\nvoid a1_abandon", "    pop_set(r,false); if (r->depth) pop_set(r,false);\n}\nvoid a1_abandon", ["nested", "nested-jump"]),
 ("close pops nothing", R, "    pop_set(r,false);\n}\nvoid a1_abandon", "    (void)pop_set; if (!r) pop_set(r,false);\n}\nvoid a1_abandon", ["sum"]),
 ("open asks for a place too few", R, "j<k;++j) im->positions[r->used++]", "j+1<k;++j) im->positions[r->used++]", ["walk", "rotate"]),
 ("release empties the next cell too", R, "    *c=(cell){0};\n    *t=(ticket){.gen", "    *c=(cell){0}; if (!cleanup && c!=r->result && !f->caller) c[1]=(cell){0};\n    *t=(ticket){.gen", ["turns", "mutual"]),
 ("a cleanup in the callee empties the caller's cell 0", R, "void a1_abandon(run *r,activation *f) {\n", "void a1_abandon(run *r,activation *f) {\n    if (f->caller) f->caller->cells[0]=(cell){0};\n", ["sum W=9"]),
 ("abandon leaves a set open", R, "    while (r->depth && r->im->sets[r->depth-1].number==f->number) pop_set(r,true);", "    if (r->depth>1 && r->im->sets[r->depth-1].number==f->number) pop_set(r,true);", ["sum W=1", "sum W=2"]),
 ("a paid call also pays another's work after a return", R, "    t->activation=f->caller->number;\n    t->site", "    t->activation=f->caller->number; ++r->spent.w;\n    t->site", ["sum"]),
 ("the content of a value changes when it is returned", R, "    t->activation=f->caller->number;\n    t->site", "    t->activation=f->caller->number; if (t->box->kind==A1_NATURAL && t->box->n.count) t->box->n.limbs[0]^=2;\n    t->site", ["sum", "nested"]),
 ("work for one call too many", R, "if (!a1_at_least(r->o->work,r->spent.w+1)) {", "if (!a1_at_least(r->o->work,r->spent.w+(s->op!=CALL))) {", ["sum W=2", "sum W=11", "sum W=1"]),
]
FOURS = [
 ("hand leaves the first argument's cell full", R, "        r->im->tickets[from->index].holder=pass+j;\n        *from=(cell){0};\n", "        r->im->tickets[from->index].holder=pass+j;\n        if (j) *from=(cell){0};\n", ["turns", "hundred"]),
 ("hand crosses the arguments", R, "        pass[j]=*from;\n        r->im->tickets[from->index].holder=pass+j;", "        pass[s->arity-1-j]=*from;\n        r->im->tickets[from->index].holder=pass+s->arity-1-j;", ["turns"]),
 ("hand closes the call's set", R, "    r->waiting=f->origin;\n", "    pop_set(r,false);\n    r->waiting=f->origin;\n", ["turns", "waits"]),
 ("hand keeps another origin", R, "    r->waiting=f->origin;\n", "    r->waiting=(producer){i,f->origin.visit,f->origin.ordinal};\n", ["turns"]),
 ("receive doesn't take the origin", R, "        if (r->handed) f->origin=r->waiting;\n", "", ["turns"]),
 ("receive doesn't reset handed", R, "        r->handed=0;\n", "", ["turns"]),
 ("carry leaves an old value in a free place", R, "?given[j]:(cell){0};", "?given[j]:given[0];", ["pass-on", "widens"]),
 ("carry forgets the last argument", R, "pass[j]=j<r->im->nodes[call].arity?", "pass[j]=j+1<r->im->nodes[call].arity?", ["turns"]),
 ("the driver enters with the wrong caller's array (text)", P, on(r"a1_carry\(r,call,given,pass,(\d+)\);", r"a1_carry(r,call,given,pass,\1); pass[1]=pass[0];"), None, ["turns"]),
 ("the driver has no way (text)", P, on(r"else if\(call==\d+\) \{ [^\n]*\}\n", ""), None, ["turns"]),
 ("the driver stops after one call (text)", P, on(r"while\(\(call=r->handed\)\);", "while(0);"), None, ["turns"]),
]
docs = dict([*((n, four(d)) for n, d in text_docs()), *((n, own(n)) for n in OWN)])
if FOUR: docs.update({r["name"]: r["start"] for r in json.loads((M2 / "development/a1_hand.json").read_bytes())}); F = F + FOURS
CC = sys.argv[1] if len(sys.argv) > 1 else "gcc"
unseen = 0
for name, unit, a, b, where in F:
    if name.startswith("return leaves") and FOUR: pass
    seen = collections.Counter(); ex = []
    for w in where:
        n, _, g = w.partition(" W="); d = grant(docs[n], int(g)) if g else docs[n]
        f = image(d, 64, CC, text=a) if unit == P else image(d, 64, CC, edits=[(unit, a, b)])
        try: z = run(f, d)
        except subprocess.TimeoutExpired: ex.append("no end"); continue
        ex.append(z.exit)
        for q in (z.trial["t"] if z.trial else []): seen[q[0]] += q[3]
        if not z.trial: # it broke down behind the first violation: only its lines are there
            for l in z.bad: seen[l[10:].split(" [")[0]] += 1
        if not z.trial: ex[-1] = "%s (killed)" % z.exit
    first = ["%s (%d)" % x for x in seen.items() if x[1]]; unseen += not first
    print("%s | %s | exits %s" % (name, "; ".join(first) or "NOT SEEN", ex))
print(TREE, CC, len(F), "faults, not seen:", unseen)
