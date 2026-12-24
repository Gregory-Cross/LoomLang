"""A planted fault for each of the sentences of next.py: does nextruns.py find it?"""
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
A = "m1_runtime.c"; N = "a1_analysis.h"
SLIPS = [
    ("p_bind", A, "    *dst=*src; t->holder=dst; *src=(cell){0};\n    return true;", "    *dst=*src; t->holder=dst;\n    return true;"),
    ("p_open", A, "    argument_set *a=&im->sets[r->depth++];\n    *a=(argument_set){f->number,site,r->used};", "    argument_set *a=&im->sets[r->depth++];\n    *a=(argument_set){f->number,site+1,r->used};"),
    ("p_receive", A, "    t->holder=dest;\n    t->activation=f->number;\n    return true;", "    t->holder=dest;\n    return true;"),
    ("p_close", A, "    pop_set(r,false);\n}\nvoid a1_abandon", "    (void)r;\n}\nvoid a1_abandon"),
    ("p_abandon", A, "    while (r->depth && r->im->sets[r->depth-1].number==f->number) pop_set(r,true);", "    if (r->depth && r->im->sets[r->depth-1].number==f->number) pop_set(r,true);"),
    ("p_return", A, "    t->ordinal=f->origin.ordinal;\n", ""),
    ("p_jump", A, "    f->number=r->activation;\n    f->bound=r->prefix;\n    return true;", "    f->bound=r->prefix;\n    return true;"),
    ("p_enter", N, "    ++r->open;\n    return true;", "    return true;"),
    ("p_select arm", N, "kept=b->slot[0]; to=s->arms[k].cell;", "kept=t->box; to=s->arms[k].cell;"),
    ("p_select none", N, "next.site=t->site; next.visit=t->visit; next.ordinal=t->ordinal;", "next.site=t->site; next.visit=t->visit;"),
    ("p_match", "a1_rules.h", "        (void)a1_fits(r,head+j,j+1,&b,&depth,NULL);\n", ""),
    ("p_tuple", A, "    e->request=(pair_t){sum+n+1,n+1};", "    e->request=(pair_t){sum+n,n+1};"),
    ("p_case", A, "b->tag=(struct case_tag){s->choice,s->alternative};", "b->tag=(struct case_tag){s->choice,0};"),
    ("p_get", A, "    e->box=x->slot[e->index];", "    e->box=x->slot[0];"),
    ("p_length", A, "    e->request=(pair_t){width+1,width};", "    e->request=(pair_t){width,width};"),
    ("p_call", A, "    for (size_t j=0;j<s->arity;++j)\n        r->im->tickets[argument(r,f,s,j)->index].assigned=true;\n", "")]
def one(k):
    name, *edit = SLIPS[k]
    env = dict(os.environ, EDITS=json.dumps([edit]), TAG="n%d" % k)
    out = subprocess.run([sys.executable, "nextruns.py", "production", sys.argv[1], sys.argv[2], sys.argv[3]], env=env, capture_output=True, text=True); lines = (out.stdout + out.stderr).splitlines()
    at = next((i for i, l in enumerate(lines) if "calls compared" in l), None)
    return name, lines[-1][:200] if at is None else "found: " + ", ".join(" ".join(l.split()) for l in lines[at + 1:] if not l.startswith("    (")) if len(lines) > at + 1 else "NOT FOUND"
if __name__ == "__main__":
    which = [k for k in range(len(SLIPS)) if len(sys.argv) < 5 or SLIPS[k][0] in sys.argv[4].split(",")]
    with ThreadPoolExecutor(2) as e:
        for x in e.map(one, which): print("%-14s %s" % x, flush=True)
