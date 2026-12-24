/* In the place of the runtime: functions that note how they are called, answer by a script, and move labelled dummy values. The text is TEXT.
   One script a line on stdin. For a bool: 0 false, 2 false with a fault, 3 false with a stop of the transport (or of a resource, if i is odd), else
   true. For a1_select: 0 is -1, else (digit-1) mod (paths+1). A script that is used up says 0. A paid call in frame DEEP is refused, and takes no digit.
   Of each call a running digest gets the name, the index, and of every open frame the row of its call and all cells; of a1_receive the array `pass`. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include TEXT
#include SIZES
#ifndef DEEP
#define DEEP 7
#endif
static char s[8192]; static size_t at,calls,label,bad,deepest,jumps; static uint64_t d; static cell result; static int talk;
static int next(void) { return s[at]>='0'?s[at++]-'0':0; }
static void mix(uint64_t x) { d=(d^x)*UINT64_C(1099511628211); if (talk) printf(" %llu",(unsigned long long)x); }
static void see(const cell *c) { uint64_t n=(uintptr_t)c->box; if (c->index!=n || c->gen!=(uint32_t)n) ++bad; mix(n); }
static cell fresh(void) { ++label; return (cell){(block *)(uintptr_t)label,label,(uint32_t)label}; }
static size_t size_of(const activation *f) { return f->caller?sizes[f->call]:sizes[0]; }
static void note(const activation *f,int name,size_t i) {
    ++calls; if (talk) printf("\n%d:",name); mix((uint64_t)name); mix(i==SIZE_MAX?999999:i);
    size_t depth=0;
    for (const activation *g=f;g;g=g->caller) {
        ++depth; mix(g->caller?g->call:0);
        if (g->caller && (g->level!=g->caller->level+1 || g->cells==g->caller->cells || g->origin.site!=g->call)) ++bad;
        for (size_t k=0;k<size_of(g);++k) see(g->cells+k);
    }
    see(&result);
    if (depth>deepest) deepest=depth;
}
static size_t depth_of(const activation *f) { size_t n=0; for (;f;f=f->caller) ++n; return n; }
static bool say(run *r,size_t i) { int a=next(); if (a==2) r->fault="x"; if (a==3) { if (i&1) r->resource="x"; else r->transport_stop=true; } return a==1 || a>3; }
#define ROW(i) (r->im->nodes+(i))
bool a1_step(run *r,activation *f,size_t i) {
    note(f,1,i); if (ROW(i)->op==CALL && depth_of(f)>=DEEP) return false;
    if (!say(r,i)) return false;
    if (ROW(i)->op!=CALL) f->cells[ROW(i)->dest]=fresh();
    return true; }
bool a1_tail(run *r,activation *f,size_t i) { note(f,2,i); return say(r,i); }
bool a1_bind(run *r,activation *f,size_t i) { note(f,3,i); if (!say(r,i)) return false; cell *a=f->cells+ROW(ROW(i)->args[0])->dest; cell v=*a; *a=(cell){0}; f->cells[ROW(i)->binding]=v; return true; }
bool a1_enter(run *r,activation *f,size_t i) { note(f,4,i); return say(r,i); }
bool a1_move(run *r,activation *f,size_t i) { note(f,5,i); if (!say(r,i)) return false; result=f->cells[i]; f->cells[i]=(cell){0}; return true; }
bool a1_release(run *r,activation *f,size_t i,bool c) { note(f,c?7:6,i); if (!say(r,i==SIZE_MAX?0:i)) return false; if (i==SIZE_MAX) result=(cell){0}; else f->cells[i]=(cell){0}; return true; }
bool a1_open(run *r,activation *f,size_t i) { note(f,8,i); return say(r,i); }
bool a1_receive(run *r,activation *f,size_t j,const cell *pass) {
    note(f,9,j); const cell *base=pass-j; for (size_t k=0;k<ROW(f->call)->arity;++k) see(base+k);
    if (!say(r,j)) return false;
    f->cells[j]=*pass; return true; }
void a1_close(run *r,activation *f) { (void)r; note(f,10,0); }
void a1_abandon(run *r,activation *f) { (void)r; note(f,11,0); }
bool a1_return(run *r,activation *f,size_t i) { note(f,12,i); if (!say(r,i)) return false; f->caller->cells[ROW(f->call)->dest]=f->cells[i]; f->cells[i]=(cell){0}; return true; }
bool a1_jump(run *r,activation *f,size_t i) {
    note(f,13,i); if (!say(r,i)) return false;
    cell v[16]; const node *n=ROW(i); ++jumps;
    for (size_t j=0;j<n->arity;++j) { cell *a=f->cells+r->im->nodes[n->args[j]].dest; v[j]=*a; }
    for (size_t j=0;j<n->arity;++j) f->cells[r->im->nodes[n->args[j]].dest]=(cell){0};
    for (size_t j=0;j<n->arity;++j) f->cells[j]=v[j];
    return true; }
int a1_select(run *r,activation *f,size_t i) {
    note(f,14,i); int a=next(); if (!a) return -1;
    const node *n=ROW(i); size_t paths=n->arity-1,k=(size_t)(a-1)%(paths+1),arms=n->alternative;
    f->cells[r->im->nodes[n->args[0]].dest]=(cell){0};
    if (k<arms) f->cells[n->arms[k].cell]=fresh(); else if (k==paths) f->cells[n->dest]=fresh();
    return (int)k; }
static run *me;
bool a1_project(run *r) { static activation none={0}; (void)none; ++calls; if (talk) printf("\n15:"); mix(15); see(&result); return say(r,0); }
int main(int n,char **v) { (void)v; talk=n>1;
    while (fgets(s,sizeof s,stdin)) {
        run r={0}; me=&r; r.im=a1_image(); at=calls=label=bad=deepest=jumps=0; d=UINT64_C(14695981039346656037); result=(cell){0};
        m1_status x=a1_root(&r); see(&result);
        printf("%s%zu %llu %s %zu %zu%s\n",talk?"\n":"",calls,(unsigned long long)d,x==M1_DONE?"done":x==M1_INVALID?"invalid":"incomplete",deepest,jumps,bad?" BAD":""); } }
