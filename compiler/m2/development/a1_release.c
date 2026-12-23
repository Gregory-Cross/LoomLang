/* Release, the walk at S1 and close, on tuples that this file builds. No image
   forms a tuple yet. a1_release.py compiles this file twice: with COUNTS it holds
   the counters of live.c, and without it the runtime and the graphs. */
#include <stdint.h>
typedef struct {
    uint64_t acquired,released,pool,pool_released,backstop,teardown,in,out,allocated,freed,held,walk;
    const char *evidence;
} account;
void account_read(account *);
#ifdef COUNTS
#include "live.c"
void account_read(account *a) {
    *a=(account){c.acquired,c.released,c.pool,c.pool_released,c.backstop,c.teardown,
                 c.final_in,c.final_out,c.allocated,c.freed,c.held,c.walk,evidence[c.fault]};
}
#else
#include <stdlib.h>
#include <string.h>
#include "a1.h"
static run *R;
static run last; /* the run as close leaves it. Close frees its buffers after its last release */
static size_t allocations,frees,given_back;
static void *counted(void *p) { ++allocations; return p; }
static void returned(void *p) { if (R && R->closing) last=*R; if (p) ++frees; free(p); }
void probe_step(run *); /* a1_release.py puts a call at the top of the release loop */
#define calloc(n,size) counted(calloc(n,size))
#define malloc(size) counted(malloc(size))
#define realloc(p,size) counted(realloc(p,size))
#define free(p) returned(p)
#include "a1_runtime.c"

static const size_t one[]={1},two[]={1,5},three[]={1,7,5};
static const char *const formals[]={"x","y","z"};
/* Only the first two make the image. The harness enters the others by index. */
static node nodes[]={
    {.occ="entry",.site="d.entry",.op=ENTRY,.definition="d"},
    {.occ="n1",.site="d.n1",.op=LOCAL,.definition="d"},
    {.occ="n2",.site="d.n2",.op=LET,.definition="d",.left=1},
    {.occ="n3",.site="d.n3",.op=SUB,.definition="d",.left=1,.right=1},
    {.occ="n4",.site="d.n4",.op=CALL,.definition="d",.callee="d",.arity=1,.args=one,.formals=formals,.dest=5},
    {.occ="n5",.site="d.n5",.op=LOCAL,.definition="d",.parent=6,.position=2,.dest=6},
    {.occ="n6",.site="d.n6",.op=CALL,.definition="d",.callee="d",.arity=2,.args=two,.formals=formals,.dest=7},
    {.occ="n7",.site="d.n7",.op=LITERAL,.definition="d",.literal="v0",.dest=5},
};
static ticket tickets[16];
static uint64_t visits[8];
static cell projection,cells[10];
static argument_set sets[2];
static producer positions[4];
static const image program={"s","b13-pair","d","x",nodes,2,16,tickets,visits,&projection,sets,positions,2,4};
const image *a1_image(void) { return &program; }
static const char *const full[]={"full destination t0","full destination t1","full destination t2","full destination t3",
    "full destination t4","full destination t5","full destination t6","full destination t7","full destination t8"};
const char *a1_full(size_t i) { return i<9?full[i]:"full destination projection"; }
const char *a1_empty(size_t i,bool read) { (void)i; (void)read; return "empty"; }
const char *a1_cell_full(size_t call,size_t i) { (void)call; return a1_full(i); }
const char *a1_cell_name(size_t call,size_t i,bool read) { (void)call; return a1_empty(i,read); }

static activation F={.cells=cells};
static const char *shape,*fault;
static bool held;
static size_t turns,before;
static block *named[5],*low; /* low: a block whose count is two short */
static bool is(const char *s) { return !strcmp(fault,s); }
static void need(bool ok,const char *why) { if (!ok) { fprintf(stderr,"harness: %s\n",why); exit(9); } }

/* One paid acquisition, by the runtime's own preflight and commit. */
static void take(size_t i,block *b) {
    event e={.i=F.number?1:0,.request={1,0},.box=b};
    line record={0};
    producer *position=NULL;
    size_t t=preflight(R,&F,i,e.i,&position);
    need(t!=SIZE_MAX,"acquisition");
    commit(R,&F,&e,cells+i,t,NULL,&record,position);
}
static void leave(size_t i) { need(a1_release(R,&F,i,false),"release of a field"); }
/* The tuple of the given cells, which are then released in reverse. OUTER marks
   the last formation of a graph, where the count faults of the controls sit. */
static block *tuple(size_t i,size_t j,const size_t *from,bool outer) {
    block *b=allocate_block(j);
    need(b!=NULL,"block");
    b->width=1; b->id.formed=++R->formed;
    for (size_t k=0;k<j;++k) b->slot[k]=cells[from[k]].box;
    for (size_t k=0;k<j;++k) {
        if (outer && k==1 && (is("retain-omitted") || is("hole-uncounted"))) continue;
        if (!(outer && k==1 && is("increment-omitted"))) ++b->slot[k]->refs;
        live_acquire();
    }
    if (outer && is("extra-child")) ++b->slot[1]->refs;
    take(i,b);
    if (outer && is("extra-root")) ++b->refs;
    for (size_t k=j;k-->0;) leave(from[k]);
    if (outer && (is("hole") || is("hole-uncounted"))) b->slot[1]=NULL;
    return b;
}
#define T(i,outer,...) tuple(i,sizeof((size_t[]){__VA_ARGS__})/sizeof(size_t),(size_t[]){__VA_ARGS__},outer)
static void let(size_t from,size_t to) {
    nodes[1].dest=from; nodes[2].binding=to;
    need(a1_bind(R,&F,2),"bind");
}
/* The entry, with P0 in its parameter, and the way out of every graph. */
static void enter(block *p0) { take(0,p0); }
static bool finish(size_t result,size_t binder) {
    if (binder) leave(binder);
    need(a1_move(R,&F,result),"move");
    leave(0);
    if (!strcmp(shape,"pool-early") || !strcmp(shape,"pool-suspended")) --R->pool[1]->refs;
    if (!strcmp(shape,"pool-suspended")) R->pool[0]->refs-=2;
    if (low) low->refs-=2;
    before=allocations;
    if (!strcmp(shape,"worked")) probe_step(R);
    size_t freed=frees;
    bool ok=held || a1_release(R,&F,SIZE_MAX,false);
    given_back=frees-freed;
    if (is("count-lost")) R->pool[0]->refs=0;
    if (!strcmp(shape,"worked")) probe_step(R);
    return ok;
}
/* let x=(p0,p0) in (x,x) */
static bool twice(block *p0) {
    enter(p0);
    take(1,p0); take(2,p0); T(3,false,1,2); let(3,4);
    take(5,cells[4].box); take(6,cells[4].box); T(7,true,5,6);
    return finish(7,4);
}
/* let a=(p0) in (a,(a)) */
static bool paths(block *p0) {
    enter(p0);
    take(1,p0); T(2,false,1); let(2,3);
    take(4,cells[3].box); take(5,cells[3].box); T(6,false,5); T(7,true,4,6);
    return finish(7,3);
}
/* let c=(p0) in ((c),(c),c) */
static bool worked(block *p0) {
    enter(p0); named[4]=p0;
    take(1,p0); named[3]=T(2,false,1); let(2,3);
    take(4,cells[3].box); named[1]=T(5,false,4);
    take(4,cells[3].box); named[2]=T(6,false,4);
    take(4,cells[3].box); named[0]=T(7,true,5,6,4);
    return finish(7,3);
}
/* let x=(p0) in ((x,x),x). Two owners of x are missing from its count, so the
   release stops with both tuples above x on the stack. */
static bool stack(block *p0) {
    enter(p0);
    take(1,p0); low=T(2,false,1); let(2,3);
    take(4,cells[3].box); take(5,cells[3].box); T(6,false,4,5);
    take(7,cells[3].box); T(8,true,6,7);
    return finish(8,3);
}
static bool deep(block *p0) {
    enter(p0); take(1,p0);
    size_t top=1;
    for (size_t i=0;i<turns;++i) {
        take(2,p0); T(4-top,false,top,2);
        top=4-top;
    }
    return finish(top,0);
}
/* A pool tuple P=(v0,v0), installed as the pool part will do it. */
static block *pooled(block *p0) {
    block *b=allocate_block(2);
    need(b!=NULL && !R->pool[1],"pool block");
    b->width=1; b->id.pool="P"; b->state=LIVE; b->pool=true; b->refs=1; live_pool_acquire();
    for (size_t k=0;k<2;++k) {
        b->slot[k]=p0;
        if (k==1 && is("retain-omitted")) continue;
        ++p0->refs; live_pool_acquire();
    }
    return R->pool[1]=b;
}
static bool pool(block *p0) {
    block *b=pooled(p0);
    enter(p0);
    if (!strcmp(shape,"pool-short")) { leave(0); R->resource="record storage"; return true; }
    take(1,b);
    if (strcmp(shape,"pool")) T(3,true,1);
    else { take(2,p0); T(3,true,1,2); }
    return finish(3,0);
}
/* Each use of a cell whose block is gone. x=(p0) has two owners in cells and
   one in its count, so the first release frees it. */
static bool dead(block *p0) {
    static cell inner[1];
    activation g={.cells=inner,.number=2,.caller=&F,.call=4,.level=2};
    enter(p0);
    if (is("literal")) { p0->refs=1; leave(0); return a1_step(R,&F,7); }
    take(2,p0); T(1,false,2);
    nodes[1].dest=1; nodes[1].binding=1; nodes[2].binding=4;
    take(3,cells[1].box); --cells[1].box->refs;
    if (is("project")) need(a1_move(R,&F,1),"move");
    if (is("return")) {
        cell pass=cells[1];
        cells[1]=(cell){0};
        need(a1_receive(R,&g,0,&pass),"receive");
    }
    leave(3);
    if (is("release")) return a1_release(R,&F,1,false);
    if (is("move")) return a1_move(R,&F,1);
    if (is("bind")) return a1_bind(R,&F,2);
    if (is("local")) return a1_step(R,&F,1);
    if (is("operand")) return a1_step(R,&F,3);
    if (is("return")) return a1_return(R,&g,0);
    if (is("project")) return a1_project(R);
    if (is("records")) { /* a second waiting operand, whose block is dead too */
        take(2,p0); T(5,false,2);
        take(3,cells[5].box); --cells[5].box->refs;
        leave(3);
        nodes[5].position=3; nodes[6].arity=3; nodes[6].args=three;
    }
    if (is("record") || is("records")) {
        event e={.i=5,.request={1,0},.box=p0};
        line l={0};
        a1_record(R,&F,&e,&l);
        free(l.data);
        return !R->fault;
    }
    need(a1_open(R,&F,4),"argument set");
    if (is("call")) return a1_step(R,&F,4);
    need(is("jump"),"use");
    return a1_jump(R,&F,4);
}
/* What discard and allocate_block refuse. */
static bool fresh(block *p0) {
    enter(p0);
    need(!allocate_block(SIZE_MAX/8) && !allocate_block(PTRDIFF_MAX/8),"block size");
    block *b=allocate_block(2);
    need(b && b->state==PRIVATE && !b->refs && b->arity==2,"fresh block");
    b->slot[0]=b->slot[1]=p0;
    discard(R,b);
    discard(R,p0);
    b=allocate_block(1);
    need(b!=NULL,"block");
    b->slot[0]=p0; ++p0->refs; live_acquire(); b->state=DYING;
    discard(R,b);
    b->state=PRIVATE; take(1,b);
    before=allocations;
    return a1_release(R,&F,1,false) && a1_release(R,&F,0,false);
}
static size_t column(const block *b) {
    size_t k=0;
    while (k<5 && named[k]!=b) ++k;
    need(k<5,"unnamed block");
    return k;
}
void probe_step(run *r) {
    if (!shape || strcmp(shape,"worked")) return;
    const block *stack[8];
    size_t n=0;
    for (const block *t=r->dying;t;t=t->link) { need(n<8,"stack"); stack[n++]=t; }
    account a;
    account_read(&a);
    printf("step ");
    if (!n) printf("-");
    while (n--) printf("%c%zu%s","TABCp"[column(stack[n])],stack[n]->refs,n?" ":"");
    printf("|");
    for (size_t k=0;k<5;++k) {
        const block *b=named[k];
        const char *space=k?" ":"";
        if (b->state==FREED) printf("%s-",space);
        else printf("%s%zu",space,b->state==DYING?(size_t)0:b->refs);
    }
    printf("|%llu|%llu|%llu\n",(unsigned long long)a.released,(unsigned long long)(a.pool_released+a.teardown),
           (unsigned long long)a.freed);
}
m1_status a1_root(run *r) {
    R=r;
    block *p0=r->input;
    bool ok=!strcmp(shape,"twice")?twice(p0):!strcmp(shape,"paths")?paths(p0):!strcmp(shape,"worked")?worked(p0):
        !strcmp(shape,"stack")?stack(p0):!strcmp(shape,"deep")?deep(p0):!strncmp(shape,"pool",4)?pool(p0):!strcmp(shape,"dead")?dead(p0):
        !strcmp(shape,"fresh")?fresh(p0):false;
    return ok?M1_DONE:M1_INVALID;
}
/* One unchecked run crashes, as it should. Without this, Windows Error Reporting shows a box or holds
   the process. The harness asks for it itself, so its parent's mode doesn't matter. */
__declspec(dllimport) unsigned int __stdcall SetErrorMode(unsigned int);
int main(int argc,char **argv) {
    SetErrorMode(3); /* SEM_FAILCRITICALERRORS and SEM_NOGPFAULTERRORBOX */
    static const m1_natural_entry naturals[]={{"v0","0"},{"v1","1"}};
    static const m1_admission admissions[]={{"h0","v0"}};
    static const m1_offer offer={.subject_sha256="s",.batch="b",.start="s",.admission="a",.admission_map="m",.build="u",
        .export_name="b",.program="p",.scope="serial-root",.observer="ordinary",.canonical="K0",.hash="H0",.profile="b13-pair",
        .reading="metered",.fixture_key="b/s@e",.schedule="no-external-interruption",.offered="h0",.select_definition="d",.select_occurrence="none",.select_visit="1",
        .work="9000000000",.construction="9000000000",.pool=naturals,.pool_count=2,.admissions=admissions,.admission_count=1};
    need(argc==5,"arguments");
    shape=argv[1]; fault=argv[2]; held=!strcmp(argv[3],"held"); turns=strtoull(argv[4],NULL,10);
    const char *why=NULL;
    m1_status status=m1_program_run(&offer,stdout,&why);
    account a;
    account_read(&a);
#define V(x) (unsigned long long)(x)
    printf("{\"status\":\"%s\",\"why\":\"%s\",\"acquired\":%llu,\"released\":%llu,\"held\":%llu,\"walk\":%llu,\"evidence\":\"%s\","
           "\"backstop\":%llu,\"pool\":%llu,\"pool_released\":%llu,\"teardown\":%llu,\"final_in\":%llu,\"final_out\":%llu,"
           "\"allocated\":%llu,\"freed\":%llu,\"allocations\":%llu,\"given_back\":%llu",status==M1_DONE?"done":status==M1_INVALID?"invalid":"other",
           why?why:"",V(a.acquired),V(a.released),V(a.held),V(a.walk),a.evidence,V(a.backstop),V(a.pool),V(a.pool_released),
           V(a.teardown),V(a.in),V(a.out),V(a.allocated),V(a.freed),V(allocations-before),V(given_back));
    A1_GUARD(release_account,printf(",\"abandoned\":%llu,\"missing_edges\":%llu,\"deepest\":%llu,\"tallest\":%llu",
        V(last.abandoned),V(last.missing_edges),V(last.deepest),V(last.tallest));)
    printf("}\n");
    return 0;
}
#endif
