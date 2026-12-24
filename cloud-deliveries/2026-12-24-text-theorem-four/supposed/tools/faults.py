"""Part A: planted faults in the runtime's copy; does textruns.py (T) or nextruns.py (N) notice? usage: faults.py CC [KEYS]"""
import os, sys, json, subprocess
A = "m1_runtime.c"
F = {
 "return: the value into the cell beside the caller's": [(A, "*src=f->cells+i,*dst=f->caller->cells+s->dest;", "*src=f->cells+i,*dst=f->caller->cells+s->dest-1;")],
 "return: into the own frame's cell": [(A, "*src=f->cells+i,*dst=f->caller->cells+s->dest;", "*src=f->cells+i,*dst=f->cells+s->dest;")],
 "return: the source stays": [(A, "#endif\n    *src=(cell){0};\n#if defined(A1_PLANT_CA1_ticket)", "#endif\n#if defined(A1_PLANT_CA1_ticket)")],
 "return: ticket keeps the callee's number": [(A, "    t->activation=f->caller->number;\n", "")],
 "receive: j goes to j+1": [(A, "    cell *dest=f->cells+j;\n", "    cell *dest=f->cells+j+1;\n")],
 "receive: takes pass[0] always": [(A, "    *dest=*pass;\n", "    *dest=*(pass-j);\n")],
 "jump: the last argument isn't moved": [(A, "    for (size_t j=0;j<s->arity;++j) {\n        cell *from=argument(r,f,s,j),*to=f->cells+j;", "    for (size_t j=0;j+1<s->arity;++j) {\n        cell *from=argument(r,f,s,j),*to=f->cells+j;")],
 "jump: the arguments in turned order": [(A, "cell *from=argument(r,f,s,j),*to=f->cells+j;", "cell *from=argument(r,f,s,j),*to=f->cells+(s->arity-1-j);")],
 "jump: the set stays open": [(A, "    pop_set(r,false);\n    f->number=r->activation;", "    f->number=r->activation;")],
 "depth: one frame too many": [(A, "f->level==A1_DEPTH;", "f->level==A1_DEPTH+1;")],
 "depth: one frame too few": [(A, "f->level==A1_DEPTH;", "f->level==A1_DEPTH-1;")],
 "depth: the tail call is tested too": [(A, "s->op==CALL && !tail && f->level==A1_DEPTH;", "s->op==CALL && (tail || !tail) && f->level==A1_DEPTH;")],
 "depth: the plan's hold loses to the guard": [(A, "            if (deep) { e.state=HOST; r->controlled=true; } else", "            if (deep) { e.state=HOST; r->controlled=true; r->fallback.length=0; e.cause=stack_guard; if (HOLDS(r,i)) a1_record(r,f,&e,&r->fallback); } else")],
 "depth: the stop isn't controlled": [(A, "            if (deep) { e.state=HOST; r->controlled=true; } else", "            if (deep) { e.state=HOST; } else")],
 "depth: no work is needed there": [(A, "        if (!a1_at_least(r->o->work,r->spent.w+1)) {", "        if (f->level!=A1_DEPTH && !a1_at_least(r->o->work,r->spent.w+1)) {")],
 "open: the set of the wrong row": [(A, "    *a=(argument_set){f->number,site,r->used};", "    *a=(argument_set){f->number,site-1,r->used};")],
 "close: takes nothing off": [(A, "    pop_set(r,false);\n}\nvoid a1_abandon", "    (void)r;\n}\nvoid a1_abandon")],
 "abandon: does nothing": [(A, "    while (r->depth && r->im->sets[r->depth-1].number==f->number) pop_set(r,true);", "    (void)r; (void)f;")],
 "call: pays 2 of work": [(A, "    event e={.i=i,.request={1,0},.cause=memory_guard};", "    event e={.i=i,.request={s->op==CALL?2:1,0},.cause=memory_guard};")],
}
env = dict(os.environ, DOCUMENTS=os.environ["LOOM_WORK"] + "/own")
def go(cmd, edits, tag, depth=None):
    out = subprocess.run([sys.executable, *cmd], env=dict(env, EDITS=json.dumps(edits), TAG=tag), capture_output=True, text=True); lines = (out.stdout + out.stderr).splitlines()
    at = next((i for i, l in enumerate(lines) if "calls compared" in l), None)
    if at is None: return "BROKEN " + " ".join(lines[-2:])[:200]
    n = lines[at].split("differences:")[1].split()[0]
    return ("NOT SEEN" if n == "0" else "seen, %s runs differ" % n) + "".join("; " + " ".join(l.split()) for l in lines[at + 1:at + 4] if not l.startswith("    ("))
if __name__ == "__main__":
    env["CC_NAME"] = sys.argv[1]
    for k, (name, edits) in enumerate(F.items()):
        if len(sys.argv) > 2 and str(k) not in sys.argv[2].split(","): continue
        a = go(["textruns.py", "4", "51", "4", "swap,letjump,mutual,sum,ackish,fours,tail3,deep4", "2,3,4"], edits, "f%d" % k)
        b = go(["nextruns.py", "production", "1", "52", "25"], edits, "g%d" % k) if "depth" not in name else "-"
        print("%-52s T: %s | N: %s" % (name, a, b), flush=True)
