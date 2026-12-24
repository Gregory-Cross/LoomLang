/* The harness. Before a call: the memory as it is, held against what it was after the last call and what C may do in between (nothing, enter, leave).
   Then the state after the call is PREDICTED from the state before and the image's table, and held against the state that is there. */
#include "a1.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#define TRIAL_SELF
#include "trial.h"
extern const size_t trial_width[]; extern const size_t trial_root;
enum { MF=72,MC=220,MV=2700,MS=2500,MP=5000 };
typedef struct { const block *box; size_t index; uint32_t gen; uint64_t digest; } V;
typedef struct { const activation *f; uint64_t number,bound,level; size_t call; producer origin; size_t n; V c[MC]; } F;
typedef struct {
    size_t n; F fr[MF]; pair_t spent; uint64_t prefix,activation; uint64_t visits[MV]; size_t depth,used; argument_set sets[MS]; producer pos[MP];
    outcome stop; const char *fault,*resource; bool transport,controlled; V result; size_t handed; producer waiting; } S;
static S last,now,want,at[MF+1];
static bool returned[MF+1]; static size_t retdest[MF+1]; static V retval[MF+1];
static bool any,handing; static size_t due=SIZE_MAX; /* due: site of the paid call that comes next, SIZE_MAX if none */
static V pass[MC]; static const cell *passat; static size_t npass; static bool carried; static int lastop; static bool ended_true;
static V drive[MF+1][MC]; static const cell *driveat[MF+1]; static size_t room[MF+1];
static size_t maxsets,maxpos,maxlevel;
/* counts */
static struct { char s[24],k[72]; unsigned long n,bad; } tally[400]; static size_t ntally; static unsigned long bads;
static void finish(void) {
    fprintf(stderr,"TRIAL {\"sets\":%zu,\"positions\":%zu,\"level\":%zu,\"bad\":%lu,\"t\":[",maxsets,maxpos,maxlevel,bads);
    for (size_t i=0;i<ntally;++i) fprintf(stderr,"%s[\"%s\",\"%s\",%lu,%lu]",i?",":"",tally[i].s,tally[i].k,tally[i].n,tally[i].bad);
    fprintf(stderr,"]}\n");
}
static void check(bool ok,const char *why,const char *s,const char *form,...) {
    char k[72]; va_list v; va_start(v,form); vsnprintf(k,sizeof k,form,v); va_end(v);
    size_t i=0; while (i<ntally && (strcmp(tally[i].s,s)||strcmp(tally[i].k,k))) ++i;
    if (i==ntally) { if (i==400) abort(); ++ntally; snprintf(tally[i].s,24,"%s",s); snprintf(tally[i].k,72,"%s",k); }
    ++tally[i].n;
    if (!ok) { ++tally[i].bad; if (++bads<=6) fprintf(stderr,"VIOLATION %s [%s] %s\n",s,k,why); }
}
static uint64_t mix(uint64_t h,uint64_t x) { h^=x+0x9e3779b97f4a7c15u+(h<<6)+(h>>2); return h*0xff51afd7ed558ccdu; }
static uint64_t content(const block *b,int deep) {
    uint64_t h=mix(b->kind,b->arity); h=mix(h,b->state==LIVE); h=mix(h,b->tag.choice); h=mix(h,b->tag.number);
    if (b->kind==A1_NATURAL) { h=mix(h,b->n.count); for (size_t i=0;i<b->n.count;++i) h=mix(h,b->n.limbs[i]); }
    if (deep<60) for (size_t i=0;i<b->arity;++i) h=mix(h,b->slot[i]?content(b->slot[i],deep+1):0);
    return h;
}
static V val(const cell *c) { V v={0}; v.box=c->box; v.index=c->index; v.gen=c->gen; if (c->box) v.digest=content(c->box,0); return v; }
/* The cell alone: a driver's array keeps old cells, whose blocks may be gone. */
static V bare(const cell *c) { V v={0}; v.box=c->box; v.index=c->index; v.gen=c->gen; return v; }
static size_t width(const activation *f) { return f->caller?trial_width[f->call]:trial_root; }
static void take(S *s,const run *r,const activation *f) {
    size_t n=0; for (const activation *a=f;a;a=a->caller) ++n;
    if (n>MF || r->im->count>MV || r->im->set_count>MS || r->im->position_count>MP) { fprintf(stderr,"HARNESS too small\n"); abort(); }
    s->n=n; for (const activation *a=f;a;a=a->caller) {
        F *x=&s->fr[--n]; x->f=a; x->number=a->number; x->bound=a->bound; x->level=a->level; x->call=a->call; x->origin=a->origin; x->n=width(a);
        for (size_t i=0;i<x->n;++i) x->c[i]=val(a->cells+i);
    }
    s->spent=r->spent; s->prefix=r->prefix; s->activation=r->activation; memcpy(s->visits,r->im->visits,r->im->count*8);
    s->depth=r->depth; s->used=r->used; for (size_t i=0;i<r->depth;++i) s->sets[i]=r->im->sets[i]; for (size_t i=0;i<r->used;++i) s->pos[i]=r->im->positions[i];
    s->stop=r->stop; s->fault=r->fault; s->resource=r->resource; s->transport=r->transport_stop; s->controlled=r->controlled; s->result=val(r->result);
#ifdef LOOM_A4
    s->handed=r->handed; s->waiting=r->waiting;
#endif
    if (r->depth>maxsets) maxsets=r->depth;
    if (r->used>maxpos) maxpos=r->used;
    if (s->n>maxlevel) maxlevel=s->n;
}
static void copy(S *d,const S *s) { /* used parts only */
    d->n=s->n; memcpy(d->fr,s->fr,s->n*sizeof(F)); memcpy((char *)d+offsetof(S,spent),(const char *)s+offsetof(S,spent),offsetof(S,sets)-offsetof(S,spent));
    memcpy(d->sets,s->sets,s->depth*sizeof *s->sets); memcpy(d->pos,s->pos,s->used*sizeof *s->pos); memcpy((char *)d+offsetof(S,stop),(const char *)s+offsetof(S,stop),sizeof(S)-offsetof(S,stop));
}
static bool veq(V a,V b) { return a.box==b.box && a.digest==b.digest && (!a.box || (a.index==b.index && a.gen==b.gen)); }
static bool peq(producer a,producer b) { return a.site==b.site && a.visit==b.visit && a.ordinal==b.ordinal; }
static char why[200];
#define NO(...) do { snprintf(why,sizeof why,__VA_ARGS__); return false; } while (0)
/* a: wanted, b: there. Position entries may differ in `free` places at most */
static bool frames_same(const S *a,const S *b,size_t upto) {
    for (size_t k=0;k<upto;++k) { const F *x=a->fr+k,*y=b->fr+k;
        if (x->f!=y->f || x->number!=y->number || x->bound!=y->bound || x->level!=y->level || x->call!=y->call || !peq(x->origin,y->origin) || x->n!=y->n) NO("frame %zu itself",k);
        for (size_t i=0;i<x->n;++i) if (!veq(x->c[i],y->c[i])) NO("frame %zu of %zu, cell %zu: wanted %s, there %s",k,b->n,i,x->c[i].box?"a value":"empty",y->c[i].box?x->c[i].box==y->c[i].box?"it with another ticket or content":"another value":"empty"); }
    return true;
}
static bool same(const run *r,const S *a,const S *b,size_t free) {
    if (a->n!=b->n) NO("frames %zu, wanted %zu",b->n,a->n);
    if (!frames_same(a,b,a->n)) return false;
    if (a->spent.w!=b->spent.w || a->spent.c!=b->spent.c) NO("spent %zu,%zu, wanted %zu,%zu",b->spent.w,b->spent.c,a->spent.w,a->spent.c);
    if (a->prefix!=b->prefix || a->activation!=b->activation) NO("prefix or activation");
    for (size_t i=0;i<r->im->count;++i) if (a->visits[i]!=b->visits[i]) NO("visits of %zu",i);
    if (a->depth!=b->depth || a->used!=b->used) NO("open sets %zu, wanted %zu; used %zu, wanted %zu",b->depth,a->depth,b->used,a->used);
    for (size_t i=0;i<a->depth;++i) if (a->sets[i].number!=b->sets[i].number || a->sets[i].site!=b->sets[i].site || a->sets[i].offset!=b->sets[i].offset) NO("set %zu",i);
    size_t d=0; for (size_t i=0;i<a->used;++i) d+=!peq(a->pos[i],b->pos[i]);
    if (d>free) NO("%zu places of sets changed",d);
    if (a->stop!=b->stop || a->fault!=b->fault || a->resource!=b->resource || a->transport!=b->transport || a->controlled!=b->controlled) NO("the end's words");
    if (!veq(a->result,b->result)) NO("the result");
    if (a->handed!=b->handed || !peq(a->waiting,b->waiting)) NO("handed or waiting");
    return true;
}
static bool held(const run *r,const S *s) { /* each full cell and its ticket name each other */
    for (size_t k=0;k<s->n;++k) for (size_t i=0;i<s->fr[k].n;++i) { const cell *c=s->fr[k].f->cells+i; if (!c->box) continue;
        const ticket *t=r->im->tickets+c->index;
        if (c->index>=r->im->capacity || t->box!=c->box || t->gen!=c->gen || t->holder!=c || t->activation!=s->fr[k].number) NO("ticket of frame %zu cell %zu",k,i); }
    return true;
}
static size_t dest(const run *r,size_t site,size_t j) { return r->im->nodes[r->im->nodes[site].args[j]].dest; }
static size_t firstof(const run *r,size_t i) { return r->im->first?r->im->first[i]:i; }
static size_t waits(const activation *f) {
#ifdef LOOM_A4
    return f->origin.site;
#else
    return f->call;
#endif
}
#ifdef LOOM_A4
#define LOOM_FOUR 1
#else
#define LOOM_FOUR 0
#endif
enum { STEP=1,RECEIVE,CLOSE,OPEN,RETURN,JUMP,RELEASE,SWEEP,OTHER,HAND };
/* a new frame on top of `want`: what C gives it */
static void fresh(const run *r,const activation *f,size_t site) {
    F *x=&want.fr[want.n++]; memset(x,0,sizeof *x); x->f=f; x->number=want.activation; x->bound=want.prefix; x->level=want.n; x->call=site; x->origin=(producer){site,want.visits[site],want.prefix}; x->n=trial_width[site]; (void)r;
}
static void before(const run *r,const activation *f,int op,size_t arg,const cell *given) {
    take(&now,r,f);
    if (!any) { any=true; atexit(finish); check(now.n==1 && !now.depth && !now.spent.w && !now.result.box,"","0 begin","root");
        for (size_t i=0;i<now.fr[0].n;++i) check(!now.fr[0].c[i].box,"root's frame","0 begin","cell of root"); return; }
    copy(&want,&last);
    size_t top=last.n-1;
    if (handing) { /* E4: the next way of the driver */
        size_t site=last.handed; --want.n; fresh(r,f,site); handing=false;
        bool ok=same(r,&want,&now,0) && op==RECEIVE && arg==0 && top>0 && f->caller==last.fr[top-1].f;
        if (ok && given!=driveat[now.n]) { ok=false; snprintf(why,sizeof why,"not the driver's array"); }
        check(ok,why,"E4 next way","arity %zu, frame %zu",r->im->nodes[site].arity,now.n>3?(size_t)99:now.n);
        npass=r->im->nodes[site].arity; passat=given; ok=true;
        for (size_t j=0;j<room[now.n];++j) if (!veq(bare(given+j),drive[now.n][j])) ok=false;
        check(ok,"the driver's array changed between hand and receive","E4 next way","pass, all %zu places",room[now.n]);
        for (size_t j=0;j<npass;++j) pass[j]=val(given+j);
        due=SIZE_MAX; return;
    }
    if (f==last.fr[top].f && now.n==last.n) {
        check(due==SIZE_MAX && same(r,&want,&now,0),due==SIZE_MAX?why:"a paid call and no entry","0 between","two calls of one function"); return; }
    if (now.n==last.n+1 && f->caller==last.fr[top].f) { /* enter */
        bool ok=due!=SIZE_MAX; size_t site=ok?due:f->call; F *x=&want.fr[top]; size_t k=r->im->nodes[site].arity;
        npass=k; passat=given; bool good=op==RECEIVE && arg==0;
        for (size_t j=0;j<k;++j) { V v=x->c[dest(r,site,j)]; pass[j]=v; if (!v.box) good=false; if (good && !veq(v,val(given+j))) good=false; }
        for (size_t j=0;j<k;++j) x->c[dest(r,site,j)]=(V){0};
        fresh(r,f,site);
        ok=ok && same(r,&want,&now,0);
        check(ok,why,"1 enter","arity %zu, sets open %s, frame %s",k,now.depth>1?">1":"1",now.n==2?"2":now.n<10?"3-9":"10-");
        check(good,"pass isn't the arguments","1 pass","arity %zu%s",k,room[now.n]&&carried?", behind a carry":"");
        carried=false; copy(&at[now.n],&now); returned[now.n]=false; due=SIZE_MAX; return;
    }
    if (now.n+1==last.n && f==last.fr[now.n-1].f) { /* leave */
        size_t gone=last.n; --want.n; bool ok=same(r,&want,&now,0) && due==SIZE_MAX;
        const char *how=returned[gone]?"true":last.stop==AFTER?"false, after a paid stop":last.stop==WORK?"false, no work":last.stop==HOST?"false, hold or guard or before-quote":last.stop==CONSTRUCTION?"false, no construction":"false, other";
        check(ok,why,"6 leave: last call",how);
        S *a=&at[gone]; if (returned[gone]) a->fr[now.n-1].c[retdest[gone]]=retval[gone];
        ok=frames_same(a,&now,now.n) && now.depth+1==a->depth; if (now.depth+1!=a->depth) snprintf(why,sizeof why,"open sets %zu, at the entry %zu",now.depth,a->depth);
        for (size_t i=0;ok && i<now.depth;++i) if (a->sets[i].number!=now.sets[i].number || a->sets[i].site!=now.sets[i].site) { ok=false; snprintf(why,sizeof why,"an outer set"); }
        check(ok,why,"6 leave: whole callee",how);
        bool sweep=op==SWEEP && arg+1==trial_root*(now.n==1)+(now.n>1?now.fr[now.n-1].n:0);
        check(returned[gone]?ended_true && op!=SWEEP:sweep,"the answer and where the caller goes on","6 leave: answer",returned[gone]?"true":"false");
        check(!now.handed,"handed isn't 0","E4 leave: handed is 0",returned[gone]?"true":"false");
        return;
    }
    check(false,"frames neither one more nor one less","0 between","order of frames");
}
static void after(const run *r,const activation *f,const char *s,const char *k,bool ret,size_t free) {
    take(&now,r,f); if (free) { size_t d=0; for (size_t i=0;i<want.used && i<now.used;++i) d+=!peq(want.pos[i],now.pos[i]); if (!d) free=0; }
    bool ok=same(r,&want,&now,free); check(ok && ret,ok?"its answer":why,s,"%s",k);
    if (!now.fault && !now.resource) { ok=held(r,&now); check(ok,why,"7 tickets","after %.1s",s); }
    copy(&last,&now);
}
#define TOP (&want.fr[want.n-1])
#define START(op,arg,p) before(r,f,op,arg,p); copy(&want,&now); lastop=op; ended_true=false
#define PAYS(ret) ((ret)||(r->stop==AFTER && !r->fault && r->prefix==want.prefix+1))
bool t_step(run *r,activation *f,size_t i,bool tail) {
    START(STEP,i,NULL); const node *s=r->im->nodes+i; bool call=s->op==CALL; size_t used=r->spent.w;
    bool ret=(tail?a1_tail:a1_step)(r,f,i); bool paid=PAYS(ret);
    want.visits[i]=++want.visits[firstof(r,i)]; if (firstof(r,i)==i) want.visits[i]=want.visits[firstof(r,i)];
    want.stop=r->stop; want.controlled=r->controlled; want.resource=r->resource; if (!ret) want.fault=r->fault; want.transport=r->transport_stop;
    if (paid) { ++want.prefix; if (call) { ++want.activation; ++want.spent.w; } else want.spent=r->spent; }
    if (!i && paid) { F *x=TOP; x->number=f->number; x->origin=f->origin; x->bound=f->bound; x->level=f->level; ++want.activation; }
    bool ok=true; if (paid && !call) { V *c=&TOP->c[s->dest]; ok=!c->box && f->cells[s->dest].box; *c=val(f->cells+s->dest); }
    char k[72]; snprintf(k,sizeof k,"%s%s",!call?"":tail?"tail ":"step ",ret?"true":r->fault?"false, fault":r->transport_stop?"false, transport":r->resource?"false, resource":r->stop==WORK?"false, no work":r->stop==AFTER?"false, commit":r->stop==CONSTRUCTION?"false, no construction":r->stop==HOST?!strcmp(r->cause,"stack guard")?"false, stack guard":"false, planned":"false, ?");
    after(r,f,call?"3 r_call":"9 other events",k,ok && (!r->fault || (!ret && getenv("TRIAL_SMALL"))),paid); /* TRIAL_SMALL: a table was made too small on purpose */
    if (call) { bool too=used+1>strtoull(r->o->work,NULL,10) && strlen(r->o->work)<18; check(!(paid && too) && !(r->stop==WORK && !ret && !r->fault && !too),"paid without work, or refused with it","3 r_call: work",paid?"paid":"not paid"); }
    if (call && ret && !tail) due=i;
    return ret;
}
bool t_receive(run *r,activation *f,size_t j,const cell *p) {
    START(RECEIVE,j,p-j);
    bool ok=p==passat+j && j<npass; for (size_t k=0;k<npass;++k) ok=ok && veq(val(passat+k),pass[k]);
    bool h=want.handed; TOP->c[j]=pass[j]; if (h) { TOP->origin=want.waiting; want.handed=0; }
    bool ret=a1_receive(r,f,j,p); for (size_t k=0;k<npass;++k) ok=ok && veq(val(passat+k),pass[k]);
    char k[72]; snprintf(k,sizeof k,"parameter %zu%s",j,h?", behind a hand":""); after(r,f,"2 receive",k,ok && ret,0); return ret;
}
static void popped(void) { --want.depth; want.used=want.sets[want.depth].offset; }
void t_close(run *r,activation *f) {
    START(CLOSE,0,NULL); bool own=want.depth && want.sets[want.depth-1].site==f->call; if (want.depth) popped();
    a1_close(r,f); after(r,f,"2 close",want.depth?"others stay open":"none is left",own,0);
}
bool t_open(run *r,activation *f,size_t i) {
    START(OPEN,i,NULL); size_t k=r->im->nodes[i].arity; bool ret=a1_open(r,f,i);
    if (ret) { want.sets[want.depth++]=(argument_set){f->number,i,want.used}; for (size_t j=0;j<k;++j) want.pos[want.used++]=(producer){0}; }
    char n[72]; snprintf(n,sizeof n,"%s, arity %zu",ret?"true":"FALSE",k); if (!ret) want.fault=r->fault; after(r,f,"2 open",n,ret||r->fault,0); return ret;
}
bool t_return(run *r,activation *f,size_t i) {
    START(RETURN,i,NULL); size_t d=r->im->nodes[waits(f)].dest; V *from=&TOP->c[i],*to=&want.fr[want.n-2].c[d];
    bool ok=from->box && !to->box && (LOOM_FOUR || f->origin.site==f->call); *to=*from; *from=(V){0}; V v=*to;
    bool ret=a1_return(r,f,i); char k[72]; snprintf(k,sizeof k,"%s, value of kind %d%s",ret?"true":"FALSE",v.box?v.box->kind:9,waits(f)!=f->call?", waits elsewhere":"");
    returned[want.n]=true; retdest[want.n]=d; retval[want.n]=v; after(r,f,"4 return",k,ok && ret,0); ended_true=true; return ret;
}
bool t_jump(run *r,activation *f,size_t i) {
    START(JUMP,i,NULL); size_t k=r->im->nodes[i].arity; V a[MC]; bool ok=true;
    for (size_t j=0;j<k;++j) { ok=ok && !TOP->c[j].box && dest(r,i,j)>=k; a[j]=TOP->c[dest(r,i,j)]; ok=ok && a[j].box; }
    for (size_t j=0;j<k;++j) TOP->c[dest(r,i,j)]=(V){0};
    for (size_t j=0;j<k;++j) TOP->c[j]=a[j];
    TOP->number=want.activation; TOP->bound=want.prefix; ok=ok && want.sets[want.depth-1].site==i; popped();
    bool ret=a1_jump(r,f,i); char n[72]; snprintf(n,sizeof n,"%s, arity %zu%s",ret?"true":"FALSE",k,want.n==1?", in root":""); after(r,f,"5 jump",n,ok && ret,0); return ret;
}
bool t_release(run *r,activation *f,size_t i,bool cleanup) {
    bool t=lastop==RETURN||ended_true; START(cleanup?SWEEP:RELEASE,i,NULL); V *c=i==SIZE_MAX?&want.result:&TOP->c[i]; bool full=c->box; *c=(V){0};
    bool ret=a1_release(r,f,i,cleanup); char k[72]; snprintf(k,sizeof k,"%s%s, %s",cleanup?"cleanup":"release",i==SIZE_MAX?" of the result":"",full?"full":"empty");
    after(r,f,"8 release",k,ret && (full||cleanup),0); ended_true=t && !cleanup; return ret;
}
void t_abandon(run *r,activation *f) {
    bool t=ended_true; START(OTHER,0,NULL); size_t n=0; while (want.depth && want.sets[want.depth-1].number==f->number) { popped(); ++n; }
    a1_abandon(r,f); after(r,f,"9 abandon",n?n>1?"more sets":"one set":"no set",true,0); ended_true=t;
}
bool t_bind(run *r,activation *f,size_t i) {
    START(OTHER,0,NULL); const node *s=r->im->nodes+i; bool ret=a1_bind(r,f,i); bool ok=true;
    if (ret) { V *a=&TOP->c[dest(r,i,0)],*b=&TOP->c[s->binding]; ok=a->box && !b->box; V v=*a; *a=(V){0}; *b=v; } else { want.resource=r->resource; want.transport=r->transport_stop; }
    after(r,f,"9 bind",ret?"true":"false",ok,0); return ret;
}
bool t_move(run *r,activation *f,size_t i) {
    START(OTHER,0,NULL); want.result=TOP->c[i]; TOP->c[i]=(V){0}; bool ret=a1_move(r,f,i); after(r,f,"9 move",ret?"true":"FALSE",ret,0); return ret;
}
bool t_enter(run *r,activation *f,size_t i) {
    START(OTHER,0,NULL); bool ret=a1_enter(r,f,i); if (ret) ++want.visits[firstof(r,i)]; want.resource=r->resource; want.transport=r->transport_stop; after(r,f,"9 enter",ret?"true":"false",true,0); return ret;
}
static void loose(run *r,activation *f,const char *k) { /* only the top frame's cells may change */
    size_t n=TOP->n; for (size_t i=0;i<n;++i) TOP->c[i]=val(f->cells+i); 
    want.resource=r->resource; want.transport=r->transport_stop; after(r,f,"9 select, match",k,true,0);
}
int t_select(run *r,activation *f,size_t i) { START(OTHER,0,NULL); int b=a1_select(r,f,i); loose(r,f,b<0?"select, below 0":"select"); return b; }
/* The search of rules, predicted from the table of heads by a matcher of this file's own: from the innermost tag outwards, all places of every rule. */
static bool own_fit(const pattern *p,const block *b,const block **out) {
    const block *way[64]; size_t n=0; bool ok=true; way[0]=b;
    while (n<p->depth && way[n]->kind==A1_CASE && way[n]->arity==1) { way[n+1]=way[n]->slot[0]; ++n; }
    if (n<p->depth) ok=false;
    for (size_t d=n;ok && d-->0;) ok=way[d]->tag.choice==p->tags[d].choice && way[d]->tag.number==p->tags[d].number;
    if (ok && !p->name) ok=way[n]->kind==A1_TUPLE && way[n]->arity==0;
    *out=way[n]; return ok;
}
int t_match(run *r,activation *f,size_t i) {
    static bool taken[100000]; START(OTHER,0,NULL); const node *s=r->im->nodes+i; size_t n=s->choice,k=0; const block *g; bool line=false;
    for (size_t t=0;t<r->im->capacity && t<100000;++t) taken[t]=r->im->tickets[t].box!=NULL;
    for (;k<s->alternative;++k) { bool all=true; for (size_t j=n;j-->0;) all&=own_fit(s->heads+k*n+j,f->cells[j].box,&g); if (all) break; }
    uint64_t sent=r->accepted; int b=a1_match(r,f,i); line=r->accepted>sent; bool ok=true; size_t vars=0; char why2[80]="";
    if (b>=0) {
        if ((size_t)b!=k) { ok=false; snprintf(why2,80,"rule %d, wanted %zu",b,k); }
        for (size_t j=0;ok && j<n;++j) { const pattern *p=s->heads+k*n+j; if (!p->name) continue; ++vars; own_fit(p,f->cells[j].box,&g); V v=val(f->cells+p->cell);
            const ticket *t=r->im->tickets+v.index;
            if (TOP->c[p->cell].box || v.box!=g || p->cell<n) { ok=false; snprintf(why2,80,"cell %zu",p->cell); }
            else if (taken[v.index] || t->site!=i || t->ordinal || t->bound!=f->bound || t->assigned) { ok=false; snprintf(why2,80,"ticket of cell %zu",p->cell); }
            taken[v.index]=true; TOP->c[p->cell]=v; }
        if (ok && !line) { ok=false; snprintf(why2,80,"no line"); }
    } else { want.fault=r->fault; want.resource=r->resource; want.transport=r->transport_stop; ok=r->fault||r->resource||r->transport_stop; if (!ok) snprintf(why2,80,"nobody noticed"); }
    char q[72]; size_t deep=0,none=0; if (b>=0) for (size_t j=0;j<n;++j) { const pattern *p=s->heads+k*n+j; if (p->depth>deep) deep=p->depth; none+=!p->name; }
    if (b>=0) snprintf(q,sizeof q,"rule %s, places %zu, variables %zu, deepest %zu%s",k==0?"0":k==1?"1":"2-",n,vars,deep,none?", a place without":"");
    else snprintf(q,sizeof q,"below 0: %s",r->fault?r->fault:r->resource?r->resource:"transport");
    after(r,f,"10 match",q,true,0); if (!ok) check(false,why2,"10 match","%s",q);
    if (b>=0) check(f->bound==r->prefix && f->number==r->activation,"not the call's own frame","10 match: when","behind entry or jump");
    return b;
}
#ifdef LOOM_A4
void t_carry(const run *r,size_t call,const cell *given,cell *p,size_t n) {
    const activation *f=last.fr[last.n-1].f; take(&now,r,f); copy(&want,&last); size_t k=r->im->nodes[call].arity,l=last.n+1; V g[MC]; bool ok=due==call && !handing;
    for (size_t j=0;j<k;++j) { V *c=&TOP->c[dest(r,call,j)]; ok=ok && c->box && veq(*c,val(given+j)); g[j]=*c; }
    for (size_t j=0;j<k;++j) TOP->c[dest(r,call,j)]=(V){0};
    ok=ok && same(r,&want,&now,0);
    a1_carry(r,call,given,p,n); take(&now,r,f); ok=ok && same(r,&want,&now,0);
    for (size_t j=0;j<k;++j) ok=ok && veq(g[j],val(p+j)) && veq(g[j],val(given+j));
    for (size_t j=k;j<n;++j) ok=ok && !p[j].box && !p[j].index && !p[j].gen;
    check(ok && k<=n,why,"E4 carry","arity %zu, room %zu",k,n);
    driveat[l]=p; room[l]=n; for (size_t j=0;j<n;++j) drive[l][j]=bare(p+j);
    carried=true; /* `last` stays: the entry is still to come, its cells are emptied there again */
}
bool t_hand(run *r,activation *f,size_t i,cell *p) {
    START(HAND,i,NULL); size_t k=r->im->nodes[i].arity,l=want.n; bool ok=p==driveat[l] && !want.handed; V a[MC],old[MC];
    for (size_t j=0;j<room[l];++j) old[j]=bare(p+j);
    for (size_t j=0;j<k;++j) { a[j]=TOP->c[dest(r,i,j)]; ok=ok && a[j].box; }
    bool ret=a1_hand(r,f,i,p);
    if (ret) { for (size_t j=0;j<k;++j) { TOP->c[dest(r,i,j)]=(V){0}; ok=ok && veq(a[j],val(p+j)) && r->im->tickets[p[j].index].holder==p+j && r->im->tickets[p[j].index].activation==f->number; old[j]=bare(p+j); }
        for (size_t j=0;j<TOP->n;++j) ok=ok && !TOP->c[j].box; /* the frame is empty then */
        ok=ok && want.depth && want.sets[want.depth-1].site==i && want.sets[want.depth-1].number==f->number; want.handed=i; want.waiting=f->origin; }
    else want.fault=r->fault;
    size_t full=0; for (size_t j=k;j<room[l];++j) full+=p[j].box!=NULL;
    if (ret) check(true,"","E4 behind the arity","%s, arity %zu of room %zu",room[l]==k?"no place":full?"an OLD CELL there":"empty",k,room[l]);
    for (size_t j=0;j<room[l];++j) ok=ok && veq(old[j],bare(p+j));
    const char *poison=getenv("TRIAL_POISON"); /* nobody may read these places: a cell that names no block */
    if (ret && poison) for (size_t j=*poison=='2'?k-1:k;j<room[l];++j) p[j]=(cell){(block *)16,(size_t)1<<40,7};
    for (size_t j=0;j<room[l];++j) drive[l][j]=bare(p+j);
    snprintf(why,sizeof why,"the array, the frame, or the set"); char n[72]; snprintf(n,sizeof n,"%s, arity %zu of room %zu",ret?"true":"false, fault",k,room[l]);
    bool w=ok; char h[200]; memcpy(h,why,200); after(r,f,"E4 hand",n,true,0); if (!w) check(false,h,"E4 hand","%s",n);
    handing=ret; return ret;
}
bool t_lost(run *r) { check(false,"a driver without the way","E4 lost","called"); return a1_lost(r); }
#endif
