/* One call at a time. a1_single.py puts this file in the place of the function `root` of an emitted text, so the image, the offer, the pool and
   the close are the real ones, and only the order of the calls comes from a script. After each call it writes the whole state on one line.
   FRAME is the length of the longest frame of the text. */
#include <stdlib.h>
#include <string.h>
#include <inttypes.h>
#define LEVELS 80
static FILE *states;
static activation frames[LEVELS];
static cell cells[LEVELS][FRAME],passed[LEVELS][FRAME];
static size_t top;
/* The n-th request for storage from now on fails, and only that one. The linker sends every request here (--wrap). */
static size_t lean;
static bool refused(void) { return lean && !--lean; }
void *__real_malloc(size_t); void *__real_calloc(size_t,size_t); void *__real_realloc(void *,size_t);
void *__wrap_malloc(size_t n) { return refused()?NULL:__real_malloc(n); }
void *__wrap_calloc(size_t n,size_t m) { return refused()?NULL:__real_calloc(n,m); }
void *__wrap_realloc(void *p,size_t n) { return refused()?NULL:__real_realloc(p,n); }

static void words(const char *s) { if (s) fprintf(states,"\"%s\"",s); else fputs("null",states); }
static void value(const block *b) {
    if (!b) { fputs("null",states); return; }
    if (b->state!=LIVE || !b->refs) { fputs("\"dead\"",states); return; }
    if (b->kind==A1_NATURAL) {
        fputs("[\"n\",\"",states);
        for (size_t i=b->n.count;i--;) fprintf(states,"%08" PRIx32,b->n.limbs[i]);
        fputs("\"]",states);
        return;
    }
    if (b->kind==A1_CASE) fprintf(states,"[\"c\",%zu,%zu",b->tag.choice,b->tag.number); else fputs("[\"t\"",states);
    for (size_t j=0;j<b->arity;++j) { fputs(",",states); value(b->slot[j]); }
    fputs("]",states);
}
static void row(const cell *c,size_t n) {
    fputs("[",states);
    for (size_t i=0;i<n;++i) { if (i) fputs(",",states); value(c[i].box); }
    fputs("]",states);
}
/* Does this full cell have its ticket, as `owner` asks? */
static bool sound(const run *r,const cell *c,uint64_t number) {
    if (!c->box) return true;
    if (c->index>=r->im->capacity) return false;
    const ticket *t=r->im->tickets+c->index;
    return t->box==c->box && t->gen==c->gen && t->holder==c && t->activation==number;
}
static void show(const run *r,int answer) {
    size_t tickets=0,full=r->result->box!=NULL;
    bool owned=sound(r,r->result,0);
    for (size_t i=0;i<r->im->capacity;++i) tickets+=r->im->tickets[i].box!=NULL;
    for (size_t k=0;k<=top;++k) for (size_t i=0;i<FRAME;++i) { full+=cells[k][i].box!=NULL; owned&=sound(r,cells[k]+i,frames[k].number); }
    fprintf(states,"{\"answer\":%d,\"cells\":[",answer);
    for (size_t k=0;k<=top;++k) { if (k) fputs(",",states); row(cells[k],FRAME); }
    fputs("],\"numbers\":[",states);
    for (size_t k=0;k<=top;++k) fprintf(states,"%s%" PRIu64,k?",":"",frames[k].number);
    fputs("],\"result\":",states); value(r->result->box);
    fprintf(states,",\"stop\":%d,\"cause\":",(int)r->stop); words(r->cause);
    fputs(",\"fault\":",states); words(r->fault); fputs(",\"resource\":",states); words(r->resource);
    fprintf(states,",\"unsent\":%d,\"planned\":%d,\"spent\":[%zu,%zu],\"prefix\":%" PRIu64 ",\"activation\":%" PRIu64 ",\"formed\":%" PRIu64
            ",\"published\":%" PRIu64 ",\"bytes\":%" PRIu64 ",\"sets\":%zu,\"places\":%zu,\"open\":%zu,\"dying\":%d,\"full\":%zu,\"tickets\":%zu,\"owned\":%d,\"visits\":[",
            r->transport_stop,r->controlled,r->spent.w,r->spent.c,r->prefix,r->activation,r->formed,r->published,r->accepted,r->depth,r->used,r->open,
            r->dying!=NULL,full,tickets,owned);
    for (size_t i=0;i<r->im->count;++i) fprintf(states,"%s%" PRIu64,i?",":"",r->im->visits[i]);
    fputs("]}\n",states);
    fflush(states);
}
static bool named(const char *a,const char *b) { return !strcmp(a,b); }
static __attribute__((noinline)) m1_status root(run *r) {
    const char *path=getenv("LOOM_SINGLE"),*out=getenv("LOOM_STATES");
    FILE *script=path?fopen(path,"rb"):NULL;
    states=out?fopen(out,"wb"):NULL;
    if (!script || !states) return M1_INVALID;
    frames[0]=(activation){.cells=cells[0]};
    m1_status status=M1_INVALID;
    char word[16];
    size_t i;
    show(r,-1);
    while (fscanf(script,"%15s %zu",word,&i)==2) {
        activation *f=frames+top;
        int a=-1; /* no answer */
        if (named(word,"step")) a=a1_step(r,f,i);
        else if (named(word,"release")) a=a1_release(r,f,i,false);
        else if (named(word,"clean")) a=a1_release(r,f,i,true);
        else if (named(word,"give")) a=a1_release(r,f,SIZE_MAX,false);
        else if (named(word,"tidy")) a=a1_release(r,f,SIZE_MAX,true);
        else if (named(word,"move")) a=a1_move(r,f,i);
        else if (named(word,"project")) a=a1_project(r);
        else if (named(word,"abandon")) a1_abandon(r,f);
        else if (named(word,"bind")) a=a1_bind(r,f,i);
        else if (named(word,"open")) a=a1_open(r,f,i);
        else if (named(word,"enter")) a=a1_enter(r,f,i);
        else if (named(word,"select")) a=a1_select(r,f,i);
        else if (named(word,"match")) a=a1_match(r,f,i);
        else if (named(word,"tail")) a=a1_tail(r,f,i);
        else if (named(word,"jump")) a=a1_jump(r,f,i);
        else if (named(word,"receive")) a=a1_receive(r,f,i,passed[top]+i);
        else if (named(word,"close")) a1_close(r,f);
        /* What the text itself does at a call: the arguments go into `pass`, their cells are emptied, and the callee has a new frame. */
        else if (named(word,"push")) {
            const node *s=r->im->nodes+i;
            if (++top==LEVELS) return M1_INVALID;
            for (size_t j=0;j<s->arity;++j) {
                cell *c=f->cells+r->im->nodes[s->args[j]].dest;
                passed[top][j]=*c; *c=(cell){0};
            }
            memset(cells[top],0,sizeof cells[top]);
            frames[top]=(activation){.cells=cells[top],.number=r->activation,.origin={i,r->im->visits[i],r->prefix},.caller=f,.call=i,
                                     .bound=r->prefix,.level=f->level+1};
        }
        else if (named(word,"return")) a=a1_return(r,f,i);
        else if (named(word,"pop")) --top;
        else if (named(word,"level")) f->level=i;
        /* States that no program of this size reaches, and a computer that refuses something. */
        else if (named(word,"spentw")) r->spent.w=SIZE_MAX-i;
        else if (named(word,"spentc")) r->spent.c=SIZE_MAX-i;
        else if (named(word,"prefix")) r->prefix=A1_LIMIT-i;
        else if (named(word,"activation")) r->activation=A1_LIMIT-i;
        else if (named(word,"visit")) r->im->visits[i]=A1_LIMIT;
        else if (named(word,"generation")) { /* of the ticket of cell i: the last one before it begins again */
            cell *c=f->cells+i;
            r->im->tickets[c->index].gen=c->gen=UINT32_MAX;
        }
        else if (named(word,"lean")) lean=i;
        else if (named(word,"unsent")) r->sink=script; /* open for reading only */
        else if (named(word,"end")) { status=i==0?M1_DONE:i==1?M1_INCOMPLETE:M1_INVALID; break; }
        else return M1_INVALID;
        if (!named(word,"lean")) lean=0;
        show(r,a);
    }
    fclose(states);
    return status; /* `script` may be the sink */
}
