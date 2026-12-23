/* What the check does not reach, or reaches only at the end. a1_root notes the pool and stops: no program runs here. */
#include "harness.h"
#include <stdlib.h>
#include <string.h>
tally counted; long allocations,fail_at=-1,held; double phase[8]; const image *the_image; char made[1<<16]; int quiet;
static bool refuse(void) { return allocations++==fail_at; }
void *counted_calloc(size_t n,size_t s) { if (refuse()) return NULL; void *p=calloc(n,s); held+=p!=NULL; return p; }
void *counted_malloc(size_t n) { if (refuse()) return NULL; void *p=malloc(n); held+=p!=NULL; return p; }
void counted_free(void *p) { held-=p!=NULL; free(p); }
const image *a1_image(void) { return the_image; }
static void spell(const run *r) {
    size_t at=0; made[0]=0;
    for (size_t i=0;i<r->registered && at+200<sizeof made;++i) {
        const block *b=r->pool[i];
        at+=(size_t)snprintf(made+at,sizeof made-at,"%.40s/%llu:%d.%zu.%zu.%zu*%zu ",b->id.pool?b->id.pool:"-",(unsigned long long)b->id.formed,b->kind,b->tag.choice,b->tag.number,b->arity,b->refs);
    }
    if (at+80<sizeof made) snprintf(made+at,sizeof made-at,"| input %.40s",r->input?r->input->id.pool:"-");
}
m1_status a1_root(run *r) { if (!quiet) spell(r); return M1_DONE; }
bool a1_report(run *r,const char *cause) {
    size_t at=(size_t)snprintf(made,sizeof made,"report %s",cause);
    for (size_t i=0;i<r->found.depth && at+30<sizeof made;++i) at+=(size_t)snprintf(made+at,sizeof made-at,"/%zu",r->found.path[i]);
    return true;
}
void live_transport(uint64_t p,int f) { (void)p; (void)f; }
void live_allocated(void){} void live_freed(void){} void live_acquire(void){} void live_pool_acquire(void){} void live_release(void){}
void live_backstop(void){} void live_pool_close(void){} void live_pool_release(void){} void live_inconsistent(void){} void live_walk(size_t n){(void)n;}
void a1_bit(void *c,unsigned p,size_t i,unsigned v){(void)c;(void)p;(void)i;(void)v;}
