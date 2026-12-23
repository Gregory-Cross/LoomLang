/* One side. -DRUNTIME="file" -DSIDE(x)=today_##x or new_##x. With -DTALLY the reads of the check are counted, with -DALLOC storage is.
   With -DWITH_ORDER the invariants of the ordered indexes are checked after the run. */
#include "harness.h"
#include <string.h>
#include <stdlib.h>
#ifdef TALLY
static int t_strcmp(const char *a,const char *b) {
    size_t i=0; while (a[i] && a[i]==b[i]) ++i;
    ++counted.texts; counted.text_bytes+=i+1;
    return (int)(unsigned char)a[i]-(int)(unsigned char)b[i];
}
static inline bool t_equal(const m1_nat *a,const m1_nat *b) {
    ++counted.values;
    if (a->count!=b->count) return false;
    for (size_t i=0;i<a->count;++i) { ++counted.limbs; if (a->limbs[i]!=b->limbs[i]) return false; }
    return true;
}
static inline int t_compare(const m1_nat *a,const m1_nat *b) {
    ++counted.values;
    if (a->count!=b->count) return a->count>b->count?1:-1;
    for (size_t i=a->count;i--;) { ++counted.limbs; if (a->limbs[i]!=b->limbs[i]) return a->limbs[i]>b->limbs[i]?1:-1; }
    return 0;
}
#define strcmp t_strcmp
#define m1_nat_equal t_equal
#define nat_compare t_compare
#endif
#ifdef ALLOC
#define calloc counted_calloc
#define malloc counted_malloc
#define free counted_free
#endif
#define m1_program_run SIDE(run)
#include RUNTIME
#undef m1_program_run
#ifdef WITH_ORDER
static size_t inspect(const check_index *x,size_t at,size_t *bad,size_t *count) { /* depth is that of a balanced tree, unless a mutant broke it */
    if (!at) return 0;
    if (++*count>x->count) { ++*bad; return 0; }
    size_t a=inspect(x,x->link[at].child[0],bad,count),b=inspect(x,x->link[at].child[1],bad,count),h=1+(a>b?a:b);
    if (h!=x->link[at].height || (a>b?a-b:b-a)>1) ++*bad;
    return h;
}
static bool inside(const text_index *x,const char *last) { /* in order, by the texts */
    size_t path[256],top=0,at=x->order.root;
    while (at || top) {
        while (at) { if (top==256) return false; path[top++]=at; at=x->order.link[at].child[0]; }
        at=path[--top];
        if (last && strcmp(last,x->text[at-1])>=0) return false;
        last=x->text[at-1]; at=x->order.link[at].child[1];
    }
    return true;
}
#endif
void SIDE(check)(const image *im,const m1_offer *o,seen *s) {
    run r={.im=im,.o=o};
    catalogue c={0};
    s->ok=check_catalogue(&r,&c);
    s->fault=r.fault; s->resource=r.resource; s->unmapped=r.unmapped; s->zero=r.zero; s->offered=c.offered;
    s->n=o->pool_count; s->slots=o->slot_count; s->literals=im->written_count; s->reserved=o->builtin_count;
    s->bad=0; s->height[0]=s->height[1]=s->height[2]=0;
    if (s->entry && c.entry && c.next && c.above && c.state && c.literal && c.reserved) {
        memcpy(s->entry,c.entry,s->slots*sizeof(size_t)); memcpy(s->next,c.next,s->n*sizeof(size_t)); memcpy(s->above,c.above,s->n*sizeof(size_t));
        for (size_t i=0;i<s->n;++i) s->state[i]=c.state[i];
        memcpy(s->literal,c.literal,s->literals*sizeof(size_t)); memcpy(s->reserve,c.reserved,s->reserved*sizeof(size_t));
    }
#ifdef WITH_ORDER
    if (c.keys.order.link && c.handles.order.link && c.contents.link) {
        const check_index *x[3]={&c.keys.order,&c.handles.order,&c.contents};
        for (int i=0;i<3;++i) { size_t count=0; s->height[i]=inspect(x[i],x[i]->root,&s->bad,&count); }
        if (!inside(&c.keys,NULL) || !inside(&c.handles,NULL)) ++s->bad;
    }
#endif
    free_catalogue(&c);
    close_run(&r);
}
/* For the measurement: the part of the check that no index changes, and one search for a number among all the numerals of the offer, as each
   paid sum or difference makes one (`lookup`). Seconds. */
#include <time.h>
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return (double)t.tv_sec+1e-9*(double)t.tv_nsec; }
double SIDE(numerals)(const image *im,const m1_offer *o,double *search) {
    run r={.im=im,.o=o}; catalogue c={0};
    c.value=calloc(o->pool_count+1,sizeof *c.value); c.count=o->pool_count;
    double t=now(); read_values(&r,&c); t=now()-t;
    if (search) {
        name_numerals(&r);
        uint32_t limb[4]={7,7,7,7}; m1_nat absent={4,limb}; size_t hits=0; double u=now();
        for (int i=0;i<50;++i) hits+=lookup(&r,&absent)!=NULL;
        *search=hits?-1:(now()-u)/50;
        while (r.names) { key *k=r.names; r.names=k->next; forget(k); }
    }
    for (size_t i=0;i<c.count;++i) m1_nat_clear(c.value+i);
    free(c.value);
    return t;
}
size_t SIDE(place)(const char *s) { return text_hash(s); }
