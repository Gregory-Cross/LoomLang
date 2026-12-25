"""Make a tree whose programs write, at their end, one row for each site: processor ticks since the event before, visits, the widest number made there.
argv: tree to change (a copy). The time between two payments belongs to the later one, so the rows add up to the whole run."""
import pathlib, sys
f = pathlib.Path(sys.argv[1], "compiler/m2/runtime/a1_runtime.c"); t = f.read_text()
def put(old, new):
    global t; assert t.count(old) == 1, (t.count(old), old); t = t.replace(old, new)
put("static bool event_step(run *r,activation *f,size_t i,bool tail) {", """#include <x86intrin.h>
#include <stdlib.h>
static struct { unsigned long long ticks,n; size_t wide[3]; } W_[70000]; static unsigned long long T_;
static void w_out(const image *im) {
    const char *p=getenv("LOOM_TICKS"); FILE *o=p?fopen(p,"w"):NULL; if (!o) return;
    for (size_t i=0;i<im->count;++i) if (W_[i].n) fprintf(o,"%s %llu %llu %zu %zu %zu\\n",im->nodes[i].site,W_[i].ticks,W_[i].n,W_[i].wide[0],W_[i].wide[1],W_[i].wide[2]);
    fclose(o);
}
static void w_wide(size_t i,int k,const block *b) { if (b && b->kind==A1_NATURAL && b->width>W_[i].wide[k]) W_[i].wide[k]=b->width; }
static bool event_step(run *r,activation *f,size_t i,bool tail) {
    if (!T_) T_=__rdtsc();""")
put("        k=NULL;\n    }\n    if (e.state==HOST) {", """        k=NULL;
        if (e.box) { w_wide(i,0,e.box); if (primitive && e.box->kind==A1_TUPLE && e.box->arity==2) { w_wide(i,1,e.box->slot[0]); w_wide(i,2,e.box->slot[1]); } }
        unsigned long long now=__rdtsc(); W_[i].ticks+=now-T_; ++W_[i].n; T_=now;
    }
    if (e.state==HOST) {""")

f.write_text(t)
