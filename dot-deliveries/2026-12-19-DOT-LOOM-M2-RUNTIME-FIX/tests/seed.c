/* A small Linux desk adapter. It calls the genuine A-1 top-level catalogue path.
   No launcher, Windows image, native observation, or workspace changes. */
#include "a1.h"
#include <stdlib.h>
#include <string.h>

static size_t fail_at, attempts, held, blocks_in, blocks_out, pool_in, pool_out;
static size_t root_calls, reports, live_lines;
static void *objects[32];
static const node nodes[]={
    {.occ="entry",.site="d.entry",.op=ENTRY,.definition="d"},
    {.occ="read",.site="d.read",.op=LOCAL,.definition="d"}
};
static ticket tickets[2];
static uint64_t visits[2];
static cell projected;
static const image subject={.subject="desk",.profile="b2-pair",.definition="d",
    .binder="d.p",.nodes=nodes,.count=2,.capacity=2,.tickets=tickets,.visits=visits,
    .projection=&projected};
extern m1_status m1_program_run(const m1_offer *,FILE *,const char **);

void *desk_calloc(size_t n, size_t width) {
    if (++attempts==fail_at) return NULL;
    if (held==sizeof objects/sizeof objects[0]) abort();
    void *p=calloc(n,width);
    if (!p) abort(); /* A real failure is not the deterministic arm. */
    objects[held++]=p;
    return p;
}
void desk_free(void *p) {
    if (!p) return;
    for (size_t i=0;i<held;++i) {
        if (objects[i]==p) {
            objects[i]=objects[--held];
            free(p);
            return;
        }
    }
    abort();
}
int _fileno(FILE *stream) { if (stream!=stdout) abort(); return 1; }
int _setmode(int fd,int mode) { if (fd!=1 || mode!=0) abort(); return 0; }
const image *a1_image(void) { return &subject; }
m1_status a1_root(run *r) {
    if (!r->input || r->prefix || r->activation || r->spent.w || r->spent.c) abort();
    ++root_calls;
    return M1_DONE; /* Healthy seed crossover only, not an execution claim. */
}
bool a1_report(run *r,const char *cause) {
    if (strcmp(cause,"unadmitted-handle") || r->prefix || r->activation) abort();
    ++reports;
    return true; /* Pre-entry crossover only, not a serialized report claim. */
}
void live_walk(size_t seen) { if (seen) abort(); }
void live_allocated(void) { ++blocks_in; }
void live_freed(void) { ++blocks_out; }
void live_pool_acquire(void) { ++pool_in; }
void live_pool_close(void) { ++pool_out; }
void live_transport(uint64_t published,int failed) {
    if (published || failed) abort();
    ++live_lines;
}
void live_acquire(void) { abort(); }
void live_release(void) { abort(); }
void live_backstop(void) { abort(); }
void a1_record(run *r,activation *f,event *e,line *l) { (void)r;(void)f;(void)e;(void)l;abort(); }
bool a1_transport(run *r,line *l) { (void)r;(void)l;abort(); }
void a1_bit(void *ctx,unsigned pos,size_t i,unsigned v) { (void)ctx;(void)pos;(void)i;(void)v;abort(); }
const char *a1_cell_name(size_t c,size_t i,bool reading) { (void)c;(void)i;(void)reading;abort(); }
const char *a1_cell_full(size_t c,size_t i) { (void)c;(void)i;abort(); }
const char *a1_empty(size_t i,bool reading) { (void)i;(void)reading;abort(); }

static const m1_natural_entry valid[]={{"v","5"},{"unused","7"}};
static const m1_natural_entry duplicate[]={{"v","5"},{"unused","5"}};
static const m1_natural_entry invalid[]={{"v","5"},{"unused","n"}};
static const m1_admission admitted[]={{"h","v"}};
static const m1_admission dangling[]={{"h","not_present"}};

static void offer(const char *name, const m1_natural_entry *p, const m1_admission *a,
                  size_t mappings, size_t fault) {
    m1_offer o={.subject_sha256="desk",.observer="ordinary",.canonical="K0",.hash="H0",
        .profile="b2-pair",.schedule="no-external-interruption",.offered="h",
        .work="2",.construction="0",.pool=p,.pool_count=2,
        .admissions=a,.admission_count=mappings};
    fail_at=fault; attempts=0; blocks_in=blocks_out=pool_in=pool_out=0;
    root_calls=reports=live_lines=0;
    const char *why=NULL;
    m1_status result=m1_program_run(&o,stdout,&why);
    if (held || blocks_in!=blocks_out || pool_in!=pool_out || live_lines!=1) abort();
    const char *status=result==M1_DONE?"DONE":result==M1_INVALID?"INVALID":
        result==M1_INCOMPLETE?"INCOMPLETE":result==M1_REPORT?"REPORT":"unexpected";
    printf("%s %zu %s %zu %zu %zu %zu %s\n",name,fault,status,
           root_calls,reports,blocks_in,pool_in,why?why:"-");
}
int main(void) {
    offer("healthy",valid,admitted,1,0);
    offer("duplicate",duplicate,admitted,1,0);
    offer("invalid",invalid,admitted,1,0);
    offer("dangling",valid,dangling,1,0);
    offer("unadmitted",valid,admitted,0,0);
    for (size_t i=1;i<=8;++i) offer("allocation",valid,admitted,1,i);
    return 0;
}
