#include "a1.h"
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <io.h>

/* A site can run many times, so no bound on the written sites bounds the
   spend. Each event checks its own sum before the affordability test. A sum
   past size_t is the fault account capacity, never a cut. Grants stay
   decimal, and a grant past size_t affords every sum that passes the check. */
_Static_assert(sizeof(size_t)==8,"A1 target");
static size_t clamped(const char *s) {
    size_t n=0;
    for (;*s;++s) {
        unsigned d=(unsigned)(*s-'0');
        if (n>(SIZE_MAX-d)/10) return SIZE_MAX;
        n=n*10+d;
    }
    return n;
}
bool a1_at_least(const char *s,size_t v) { return clamped(s)>=v; }
size_t a1_short(const char *s,size_t v) {
    size_t n=clamped(s);
    return v>n ? v-n : 0;
}
static bool fail(run *r,const char *why) { r->fault=why; return false; }
static const char memory_guard[]="memory guard",stack_guard[]="stack guard";
/* Faults that name an activation. After a jump one cell can hold a ticket of
   an earlier activation of the same frame. */
static bool fail_numbers(run *r,const char *what,const char *where,uint64_t frame,const char *other,uint64_t n) {
    static char diagnostic[320]={1};
    int size=snprintf(diagnostic,sizeof diagnostic,"%s %s frame %llu %s %llu",what,where,
                      (unsigned long long)frame,other,(unsigned long long)n);
    return fail(r,size>0 && (size_t)size<sizeof diagnostic?diagnostic:what);
}
static bool jumped(const activation *f) { return f->bound>f->origin.ordinal; }
/* The printed names carry the words full destination. Keep the name alone. */
static const char *cell_name(const activation *f,size_t i) {
    return a1_cell_full(f->call,i)+sizeof "full destination";
}
static block *allocate_block(void) {
    block *b=calloc(1,sizeof *b);
    if (b) live_allocated();
    return b;
}
static void discard(block *b) {
    if (b) { m1_nat_clear(&b->n); free(b); live_freed(); }
}
static void drop(block *b) { if (--b->refs==0) discard(b); }
static key *make_key(const m1_nat *n,name id) {
    key *k=calloc(1,sizeof *k);
    if (!k) return NULL;
    if (m1_nat_copy(&k->digits,n)!=NAT_OK) { free(k); return NULL; }
    k->id=id;
    return k;
}
static void forget(key *k) {
    if (k) { m1_nat_clear(&k->digits); free(k); }
}
static key *lookup(run *r,const m1_nat *n) {
    for (key *k=r->names;k;k=k->next)
        if (!nat_compare(&k->digits,n)) return k;
    return NULL;
}
static m1_status seed(run *r) {
    const m1_offer *o=r->o;
    if (o->pool_count>PTRDIFF_MAX/sizeof(block *)) return M1_INCOMPLETE;
    r->pool=calloc(o->pool_count?o->pool_count:1,sizeof(block *));
    if (!r->pool) return M1_INCOMPLETE;
    const char *input=NULL;
    for (size_t i=0;i<o->admission_count;++i)
        if (!strcmp(o->admissions[i].handle,o->offered)) input=o->admissions[i].reference;
    for (size_t i=0;i<o->pool_count;++i) {
        const char *id=o->pool[i].key;
        m1_nat value={0};
        m1_num parsed=m1_nat_parse(&value,o->pool[i].decimal);
        if (parsed!=NAT_OK) return parsed==NAT_INVALID?M1_INVALID:M1_INCOMPLETE;
        bool admitted=input && !strcmp(id,input);
        bool root=admitted;
        for (size_t j=1;j<r->im->count;++j) {
            const node *p=&r->im->nodes[j];
            if (p->op==LITERAL && !strcmp(p->literal,id)) root=true;
        }
        if (lookup(r,&value)) { m1_nat_clear(&value); return M1_INVALID; }
        key *k=make_key(&value,(name){id,0});
        if (!k) { m1_nat_clear(&value); return M1_INCOMPLETE; }
        k->next=r->names; r->names=k;
        if (!root) { m1_nat_clear(&value); continue; }
        block *b=allocate_block();
        if (!b) { m1_nat_clear(&value); return M1_INCOMPLETE; }
        b->n=value; b->id=k->id; b->refs=1;
        r->pool[i]=b; live_pool_acquire();
        if (m1_nat_width(&value,&b->width)!=NAT_OK) return M1_INCOMPLETE;
        if (admitted) r->input=b;
    }
    return (!input || r->input)?M1_OK:M1_INVALID;
}
static void close_run(run *r) {
    size_t n=0;
    for (size_t i=0;i<r->im->capacity;++i)
        if (r->im->tickets[i].box) ++n;
    live_walk(n);
    for (size_t i=0;i<r->im->capacity;++i) {
        ticket *t=r->im->tickets+i;
        if (t->box) { drop(t->box); t->box=NULL; live_backstop(); }
    }
    if (r->pool) for (size_t i=0;i<r->o->pool_count;++i)
        if (r->pool[i]) { drop(r->pool[i]); live_pool_close(); }
    free(r->fallback.data);
    free(r->pool);
    while (r->names) { key *k=r->names; r->names=k->next; forget(k); }
}
static ticket *owner(run *r,activation *f,cell *c,size_t index) {
    if (!c->box) { fail(r,a1_cell_name(f->call,index,true)); return NULL; }
    if (c->index>=r->im->capacity) { fail(r,"ticket index"); return NULL; }
    ticket *t=r->im->tickets+c->index;
    if (!t->box) { fail(r,"retired ticket"); return NULL; }
    if (t->gen!=c->gen) { fail(r,"ticket generation"); return NULL; }
    if (jumped(f) && c!=r->result && t->holder==c && t->activation!=f->number) {
        fail_numbers(r,"holder activation",cell_name(f,index),f->number,"ticket",t->activation);
        return NULL;
    }
#ifdef A1_PLANT_CP3b
    if (r->prefix!=5)
#endif
    if (t->holder!=c || t->activation!=(c==r->result?0:f->number)) { fail(r,"holder pair"); return NULL; }
    if (t->box!=c->box) { fail(r,"block comparison"); return NULL; }
    return t;
}
bool a1_release(run *r,activation *f,size_t i,bool cleanup) {
    cell *c=i==SIZE_MAX?r->result:f->cells+i;
#ifdef A1_PLANT_A431
    if (!cleanup && f->number==2 && i==0) {
        A1_OBS(r,A1_CONTROL,c->box && r->im->tickets[c->index].ordinal==2 && !f->cells[1].box);
        return true;
    }
#endif
#if defined(A1_PLANT_CP1) || defined(A1_PLANT_CP1_omit)
    if (cleanup && !f->caller && !i) {
        r->current=0;
        A1_OBS(r,A1_CONTROL,c->box && r->im->tickets[c->index].ordinal==1);
        return true;
    }
#endif
#ifdef A1_PLANT_CB3x
    if (cleanup && i==2) {
        ticket *saved=r->im->tickets+c->index;
        r->current=saved->site;
        A1_OBS(r,A1_CONTROL,c->box && saved->holder==c && saved->ordinal==3 && !f->cells[3].box);
        return true;
    }
#endif
#ifdef A1_PLANT_CL1s
    if (cleanup && !f->caller && !i) {
        const ticket *t=r->im->tickets+c->index;
        A1_OBS(r,A1_CONTROL,c->box && t->holder==c && t->ordinal==1 && t->activation==1 && r->stop==HOST);
        return true;
    }
#endif
#ifdef A1_PLANT_DC6x
    /* The entry never returns, so this normal release is the jump's. */
    if (!cleanup && !i) {
        const ticket *t=r->im->tickets+c->index;
        A1_OBS(r,A1_CONTROL,c->box && t->holder==c && t->activation==f->number && f->number+1==r->activation);
        return true;
    }
#endif
#ifdef A1_PLANT_TJ1
    if (!cleanup && i==2 && f->number==1) {
        const ticket *t=r->im->tickets+c->index;
        A1_OBS(r,A1_CONTROL,c->box && t->holder==c && t->ordinal==3 && t->activation==1);
        return true;
    }
#endif
#ifdef A1_O9_LIVE
    if (cleanup) {
        if (!r->observation) {
            size_t live=0;
            for (size_t j=0;j<r->im->capacity;++j) if (r->im->tickets[j].box) ++live;
            A1_OBS(r,A1_CONTROL,live==A1_O9_LIVE && f->number==64 && f->level==64);
        }
        return true;
    }
#endif
    if (!c->box) return cleanup || fail(r,a1_cell_name(f->call,i,false));
    ticket *t=owner(r,f,c,i);
    if (!t) return false;
    block *b=t->box;
#ifdef A1_PLANT_IX0C
    if (b->refs==1 && b->id.formed==1) {
        key **p=&r->names;
        while (*p && (*p)->id.formed!=1) p=&(*p)->next;
        if (*p) { key *dead=*p; *p=dead->next; forget(dead); A1_OBS(r,"forget-first",!lookup(r,&b->n)); }
    }
#endif
    *c=(cell){0};
    *t=(ticket){.gen=t->gen+1u};
    live_release(); drop(b);
    return true;
}
bool a1_move(run *r,activation *f,size_t i) {
    cell *src=f->cells+i;
    ticket *t=owner(r,f,src,i);
    if (!t) return false;
    A1_GUARD(move_empty,if (r->result->box) return fail(r,"full projection destination");)
    *r->result=*src; t->holder=r->result; t->activation=0;
    *src=(cell){0};
    return true;
}
/* A pending set owns producers only. Cells remain the sole ticket handles. */
static argument_set *find_set(run *r,activation *f,size_t site) {
    for (size_t n=r->depth;n;--n) {
        argument_set *a=&r->im->sets[n-1];
        if (a->number==f->number && a->site==site) return a;
    }
    fail(r,"argument set closed");
    return NULL;
}
bool a1_open(run *r,activation *f,size_t site) {
    const image *im=r->im;
    size_t k=im->nodes[site].arity;
    if (k>im->position_count-r->used) return fail(r,"argument set width");
    if (r->depth==im->set_count) return fail(r,"argument set table");
    argument_set *a=&im->sets[r->depth++];
    *a=(argument_set){f->number,site,r->used};
    for (size_t j=0;j<k;++j) im->positions[r->used++]=(producer){0};
    return true;
}
static void pop_set(run *r,bool cleanup) {
    (void)cleanup;
    argument_set *a=&r->im->sets[--r->depth];
    r->used=a->offset;
    *a=(argument_set){0};
}
void a1_close(run *r,activation *f) {
    /* No intervening event since this specific call passed its check. */
    (void)f;
#ifdef A1_PLANT_A432
    if (r->depth==2 && r->prefix==3) {
        argument_set *outer=r->im->sets;
        outer->number=0;
        A1_OBS(r,A1_CONTROL,!outer->number && outer[1].number==f->caller->number && outer[1].site==f->call && f->call==r->current);
        return;
    }
#endif
    pop_set(r,false);
}
void a1_abandon(run *r,activation *f) {
    while (r->depth && r->im->sets[r->depth-1].number==f->number) pop_set(r,true);
}
bool a1_bind(run *r,activation *f,size_t i) {
    const node *s=r->im->nodes+i;
    cell *src=f->cells+r->im->nodes[s->left].dest,*dst=f->cells+s->binding;
    ticket *t=owner(r,f,src,r->im->nodes[s->left].dest);
    if (!t) return false;
    A1_GUARD(binder_empty,if (dst->box) return fail(r,a1_cell_full(f->call,s->binding));)
    *dst=*src; t->holder=dst; *src=(cell){0};
    return true;
}
static producer *landing(run *r,activation *f,const node *s) {
    while (s->parent && s->position==2 && r->im->nodes[s->parent].op==LET)
        s=r->im->nodes+s->parent;
    if (!s->parent || r->im->nodes[s->parent].op!=CALL) return NULL;
    argument_set *a=find_set(r,f,s->parent);
    return a?r->im->positions+a->offset+s->position-1:NULL;
}
static cell *argument(run *r,activation *f,const node *s,size_t j) {
#ifdef A1_PLANT_A429a
    j=0;
#endif
    return f->cells+r->im->nodes[s->args[j]].dest;
}
static bool argument_fault(run *r,size_t j,const char *why) {
    static char diagnostic[80]={1};
    snprintf(diagnostic,sizeof diagnostic,"argument %zu %s",j+1,why);
    return fail(r,diagnostic);
}
static bool check_call(run *r,activation *f,size_t i) {
    const node *s=r->im->nodes+i;
    argument_set *a=find_set(r,f,i);
    if (!a) return false;
    for (size_t j=0;j<s->arity;++j) {
        cell *c=argument(r,f,s,j);
        if (!c->box) return argument_fault(r,j,"empty");
        if (c->index>=r->im->capacity) return argument_fault(r,j,"index");
        ticket *t=r->im->tickets+c->index;
        if (!t->box) return argument_fault(r,j,"retired");
        if (t->gen!=c->gen) return argument_fault(r,j,"generation");
        if (t->holder!=c || t->activation!=f->number) return argument_fault(r,j,"holder pair");
        if (t->box!=c->box) return argument_fault(r,j,"block");
        if (t->assigned) return argument_fault(r,j,"assigned");
        if (t->ordinal!=r->im->positions[a->offset+j].ordinal) return argument_fault(r,j,"producer");
    }
    for (size_t j=0;j<s->arity;++j)
        for (size_t k=0;k<j;++k)
            if (argument(r,f,s,j)->index==argument(r,f,s,k)->index)
                return fail(r,"argument distinctness");
    for (size_t j=0;j<s->arity;++j)
        r->im->tickets[argument(r,f,s,j)->index].assigned=true;
    return true;
}
bool a1_receive(run *r,activation *f,size_t j,const cell *pass) {
    cell *dest=f->cells+j;
    A1_GUARD(parameter_empty,if (dest->box) return fail(r,a1_cell_full(f->call,j));)
    *dest=*pass;
    ticket *t=r->im->tickets+dest->index;
    t->holder=dest;
    t->activation=f->number;
    return true;
}
bool a1_return(run *r,activation *f,size_t i) {
    const node *s=r->im->nodes+f->call;
#ifdef A1_PLANT_CP4
    cell *a=f->cells,*b=a+1;
    b->index=a->index; b->gen=a->gen;
    A1_OBS(r,A1_CONTROL,b->box && b->box==a->box && b->index==a->index && b->gen==a->gen);
#endif
    (void)landing(r,f->caller,s);
    if (r->fault) return false;
    cell *src=f->cells+i,*dst=f->caller->cells+s->dest;
    ticket *t=owner(r,f,src,i);
    if (!t) return false;
    A1_GUARD(return_empty,if (dst->box) return fail(r,a1_cell_full(f->caller->call,s->dest));)
    *dst=*src;
    t->holder=dst;
    t->activation=f->caller->number;
    t->site=f->origin.site;
    t->visit=f->origin.visit;
    t->ordinal=f->origin.ordinal;
    *src=(cell){0};
#if defined(A1_PLANT_CA1_ticket) || defined(A1_PLANT_CA1_set)
    if (s->parent) {
        producer *p=landing(r,f->caller,s);
        if (!p) return false;
        r->current=f->call;
#ifdef A1_PLANT_CA1_ticket
        t->ordinal=2;
        A1_OBS(r,A1_CONTROL,t->ordinal==2 && p->ordinal==3 && t->holder==dst && !t->assigned);
#else
        p->ordinal=2;
        A1_OBS(r,A1_CONTROL,t->ordinal==3 && p->ordinal==2 && t->holder==dst && !t->assigned);
#endif
    }
#endif
    return true;
}
/* O8. The paid self tail call keeps the frame. Its record has been delivered,
   and the binders and the old formals are released. Move the arguments into
   the formals, close the call's own set, and adopt the new number. The origin,
   the caller, the call and the level stay, for the return of this frame. */
bool a1_jump(run *r,activation *f,size_t i) {
    const node *s=r->im->nodes+i;
    for (size_t j=0;j<s->arity;++j) {
        cell *from=argument(r,f,s,j),*to=f->cells+j;
        ticket *t=r->im->tickets+from->index;
        A1_GUARD(jump_empty,if (to->box)
            return fail_numbers(r,"jump full destination",s->formals[j],f->number,"source",t->ordinal);)
        *to=*from;
        t->holder=to;
        t->activation=r->activation;
        *from=(cell){0};
    }
    pop_set(r,false);
    f->number=r->activation;
    f->bound=r->prefix;
    return true;
}
static size_t preflight(run *r,activation *f,size_t destination,size_t site,producer **position) {
    const node *s=r->im->nodes+site;
    size_t i=0;
#if defined(A1_PLANT_A433) || defined(A1_PLANT_A433p)
    i=site;
#ifdef A1_PLANT_A433p
    if (i<r->im->capacity && r->im->tickets[i].box) i=r->im->capacity;
#endif
#elif defined(A1_PLANT_A434)
    i=(size_t)r->prefix;
#else
    while (i<r->im->capacity && r->im->tickets[i].box) ++i;
#endif
    if (i==r->im->capacity) { fail(r,"ticket table"); return SIZE_MAX; }
    (void)f; (void)destination;
    A1_GUARD(acquisition_empty,if (f->cells[destination].box) {
        const ticket *t=r->im->tickets+f->cells[destination].index;
        if (jumped(f) && t->activation!=f->number)
            fail_numbers(r,"full destination",cell_name(f,destination),f->number,"ticket",t->activation);
        else fail(r,a1_cell_full(f->call,destination));
        return SIZE_MAX;
    })
    *position=landing(r,f,s);
    if (r->fault) return SIZE_MAX;
    if (r->prefix==A1_LIMIT) { fail(r,"commit ordinal"); return SIZE_MAX; }
    return i;
}
static void commit(run *r,activation *f,event *e,cell *dst,size_t i,key *k,line *record,producer *position) {
    if (!e->i) {
        f->number=++r->activation;
        f->origin=(producer){0,r->im->visits[0],r->prefix+1};
        f->bound=r->prefix+1;
        f->level=1;
    }
    if (r->im->nodes[e->i].op==CALL) ++r->activation;
    ++r->prefix;
    if (position) *position=(producer){e->i,r->im->visits[e->i],r->prefix};
#ifdef A1_PLANT_A429a
    if (position) position[1]=*position;
#endif
    r->pending=*record;
    *record=(line){0};
    ++r->published;
    if (dst) {
        ticket *t=r->im->tickets+i;
#ifdef A1_PLANT_A433
        uint32_t prior=t->gen;
        bool collision=t->box && t->ordinal==3 && t->holder==f->caller->cells+r->im->nodes[t->site].dest;
#endif
        *t=(ticket){e->box,dst,f->number,r->prefix,r->im->visits[e->i],t->gen,false,e->i};
        *dst=(cell){e->box,i,t->gen};
        ++e->box->refs; live_acquire();
#ifdef A1_PLANT_A433
        if (r->prefix==7) A1_OBS(r,A1_CONTROL,collision && t->holder==dst && t->ordinal==7 && t->gen==prior);
#endif
#ifdef A1_PLANT_A429
        if (r->prefix==3) {
            cell *a=f->cells+1;
            dst->index=a->index; dst->gen=a->gen;
            A1_OBS(r,A1_CONTROL,dst->box && dst->index==a->index && dst->gen==a->gen);
        }
#endif
#if defined(A1_PLANT_CA1p_ticket) || defined(A1_PLANT_CA1p_set)
        if (position && r->prefix==4) {
#ifdef A1_PLANT_CA1p_ticket
            t->ordinal=2;
            A1_OBS(r,A1_CONTROL,t->ordinal==2 && position->ordinal==4 && t->holder==dst && !t->assigned);
#else
            position->ordinal=2;
            A1_OBS(r,A1_CONTROL,t->ordinal==4 && position->ordinal==2 && t->holder==dst && !t->assigned);
#endif
        }
#endif
    }
    if (k) { k->next=r->names; r->names=k; r->formed=k->id.formed;
#ifdef A1_PLANT_NM1X
        ++r->per_op[r->im->nodes[e->i].op==ADD];
#endif
    }
#ifdef A1_PLANT_IX0D
    if (e->hit) ++r->formed;
#endif
    r->spent.w+=e->request.w; r->spent.c+=e->request.c;
    r->latest=e->request;
    if (!strcmp(r->o->select_definition,r->im->nodes[e->i].definition) &&
        !strcmp(r->o->select_occurrence,r->im->nodes[e->i].occ) &&
        clamped(r->o->select_visit)==r->im->visits[e->i]) {
        r->sampled=true; r->sample_cost=r->latest; r->sample_spent=r->spent;
    }
}

static bool prepare_stop(run *r,activation *f,event *e) {
    r->fallback.length=0;
#ifdef A1_FAIL_KIND
    r->fallback.growth=0;
#endif
    A1_WATCH(&r->fallback,r,1);
    e->state=HOST;
    a1_record(r,f,e,&r->fallback);
    if (r->fault) return false;
    if (r->fallback.failed) { r->resource="stop record storage"; return false; }
    e->state=PAID;
    return true;
}
static bool scheduled(const run *r,size_t i) {
    const m1_offer *o=r->o;
    const node *s=r->im->nodes+i;
    return !o->schedule && !strcmp(o->stop_definition,s->definition) &&
        !strcmp(o->stop_occurrence,s->occ) && clamped(o->stop_visit)==r->im->visits[i];
}
static bool arith(run *r,activation *f,event *e,key **reservation) {
    const node *s=r->im->nodes+e->i;
    ticket *l=owner(r,f,f->cells+r->im->nodes[s->left].dest,r->im->nodes[s->left].dest);
    if (!l) return false;
    ticket *right=owner(r,f,f->cells+r->im->nodes[s->right].dest,r->im->nodes[s->right].dest);
    if (!right) return false;
    block *x=e->x=l->box,*y=e->y=right->box;
    bool add=s->op==ADD;
    if (!a1_price(add,x->width,y->width,&e->q)) return fail(r,"quote capacity");
    e->request.w=e->q.w;
    if (e->q.w>SIZE_MAX-r->spent.w || e->q.hi>SIZE_MAX-r->spent.c)
        return fail(r,"account capacity");
    e->deficit.w=a1_short(r->o->work,r->spent.w+e->q.w);
    if (e->deficit.w) {
        e->state=WORK;
#ifdef A1_PLANT_A5
        /* Wrong precedence when both shortfalls are proved from the headers. */
        if (a1_short(r->o->construction,r->spent.c+e->q.lo)) r->construction_first=true;
#endif
        e->request.c=e->q.lo;
        e->unknown_c=e->q.lo!=e->q.hi;
        e->deficit.c=a1_short(r->o->construction,r->spent.c+e->q.lo);
        e->unknown_d=e->deficit.c!=a1_short(r->o->construction,r->spent.c+e->q.hi);

        return true;
    }
    A1_WATCH(&e->reads,r,11);
    /* The work hold is private. The settled pair changes only at commit. */
#ifdef A1_PLANT_A17_SKIP
    size_t width=e->q.lo;
    if (a1_at_least(r->o->construction,r->spent.c+1))
        width=add?nat_size_add(&x->n,&y->n,&e->q,e):nat_size_sub(&x->n,&y->n,&e->q,e);
    else { A1_OBS(r,"skip-scan",!e->reads.length); }
#else
    size_t width=add?nat_size_add(&x->n,&y->n,&e->q,e):nat_size_sub(&x->n,&y->n,&e->q,e);
#endif
    if (e->reads.failed) { r->resource="record storage"; return false; }
    e->request.c=width;
#ifdef A1_PLANT_A16_ROUND
    e->request.c=32*((width-1)/32+1);
#endif
#ifdef A1_PLANT_A16_COUNT
    e->request.c=(width-1)/32+1;
#endif
    e->deficit.c=a1_short(r->o->construction,r->spent.c+e->request.c);
    if (e->deficit.c) { e->state=CONSTRUCTION; return true; }
    size_t count;
    if (!a1_space(width,&count) || count>(PTRDIFF_MAX-sizeof(block)-sizeof(key))/(2*sizeof(uint32_t)))
        return fail(r,"stage size");
    /* Every operand and balance in the emergency line is now known.
       Retain its buffer until close, including on a failed growth. */
    if (!prepare_stop(r,f,e)) return false;
    /* The full hold replaces the work hold. */
#ifdef A1_PLANT_G34_after_hold
    if (scheduled(r,e->i)) { e->state=HOST; r->controlled=true; return true; }
#endif
#ifdef A1_PLANT_A13
    A1_OBS(r,"allocate",!e->box);
    r->planted_guard=true;
    e->state=HOST; return true;
#endif
#ifdef A1_PLANT_PH1
    if (r->prefix==6) {
        for (size_t i=0;i<r->im->capacity;++i) {
            block *prior=r->im->tickets[i].box;
            if (prior && prior->id.formed==1) { e->box=prior; e->hit=true; A1_OBS(r,"reuse-first",e->box==prior && prior->refs); return true; }
        }
    }
#endif
    block *b=e->box=allocate_block();
    if (!b || !a1_reserve(&b->n,width)) { e->state=HOST; return true; }
    if (!(add?nat_add(&b->n,&x->n,&y->n):nat_sub_floor(&b->n,&x->n,&y->n)) ||
        m1_nat_width(&b->n,&b->width)!=NAT_OK) return fail(r,"digit fill");
    key *found=lookup(r,&b->n);
#ifdef A1_PLANT_IX0AX
    found=NULL;
#endif
    if (found) { e->hit=true; b->id=found->id; }
    else {
#ifdef A1_PLANT_IN1
        A1_OBS(r,"reserve",b && !b->refs && !*reservation);
        r->planted_guard=true;
        e->state=HOST; return true;
#endif
        *reservation=make_key(&b->n,(name){0});
        if (!*reservation) { e->state=HOST; return true; }
        if (r->formed==A1_LIMIT) return fail(r,"formed");
        b->id.formed=r->formed+1;
#ifdef A1_PLANT_NM1X
        b->id.formed=r->per_op[add]+1;
#endif
        (*reservation)->id=b->id;
    }
#ifdef A1_PLANT_A14
    if (e->state==PAID) e->state=AFTER;
#endif
    return true;
}
static bool event_step(run *r,activation *f,size_t i,bool tail) {
    const node *s=r->im->nodes+i;
#ifdef A1_PLANT_A430
    if (r->prefix==5 && s->binder_site) {
        r->current=i;
        if (!a1_release(r,f,s->binding,false)) return false;
        A1_OBS(r,A1_CONTROL,!f->cells[s->binding].box);
    }
#endif
    uint64_t *v=r->im->visits+i;
    if (*v==A1_LIMIT) return fail(r,"site visit");
    ++*v;
#ifdef A1_OBSERVE
    r->current=i;
#endif
    event e={.i=i,.request={1,0},.cause=memory_guard};
#ifdef A1_PLANT_A17_PAD
    e.trace=r;
#endif
    key *k=NULL;
    line record={0};
    bool primitive=s->op>=ADD;
    if (!primitive) {
        if (s->op==LITERAL) {
            for (size_t j=0;j<r->o->pool_count;++j)
                if (!strcmp(s->literal,r->o->pool[j].key)) e.box=r->pool[j];
        } else if (s->op==ENTRY) e.box=r->input;
        else if (s->op==LOCAL) {
            ticket *root=owner(r,f,f->cells+s->binding,s->binding);
            if (!root) goto cancel;
            e.box=root->box;
        }
        if (s->op!=CALL && !e.box) { fail(r,a1_empty(i,true)); goto cancel; }
    }
#ifndef A1_PLANT_G34_after_hold
    if (scheduled(r,i)) {
        /* The visit counts. There is no quote, so no check, hold or debit. */
        e.before=true; e.cause=r->o->stop_cause;
        if (!prepare_stop(r,f,&e)) goto cancel;
        e.state=HOST; r->controlled=true;
    } else
#endif
    if (primitive) {
        if (!arith(r,f,&e,&k)) goto cancel;
    } else {
        if (s->op==CALL && !check_call(r,f,i)) goto cancel;
        if (r->spent.w==SIZE_MAX) { fail(r,"account capacity"); goto cancel; }
        if (!a1_at_least(r->o->work,r->spent.w+1)) {
            e.deficit.w=1; e.state=WORK;
        } else {
            /* The level and the kind of edge fix the cause, so one line serves
               every stop after the hold. The limit itself acts after the hold. */
            bool deep=s->op==CALL && !tail && f->level==A1_DEPTH;
            if (deep) e.cause=stack_guard;
            if (s->op==CALL && !prepare_stop(r,f,&e)) goto cancel;
            if (deep) { e.state=HOST; r->controlled=true; } else
#ifdef A1_PLANT_DC2_twin
            if (s->op==CALL && f->level==50) {
                e.state=HOST;
                r->planted_guard=true;
                A1_OBS(r,A1_CONTROL,f->number==50 && r->activation==50 && *v==1 && argument(r,f,s,0)->box);
            } else
#endif
#if defined(A1_PLANT_CB3) || defined(A1_PLANT_CB3x)
            if (s->op==CALL) {
                e.state=HOST;
                r->planted_guard=true;
                A1_OBS(r,A1_CONTROL,r->activation==1 && r->depth==1 && *v==1 &&
                       argument(r,f,s,0)->box && argument(r,f,s,1)->box && argument(r,f,s,2)->box);
            } else
#endif
            if ((s->op==ENTRY || s->op==CALL) && r->activation==A1_LIMIT) {
                fail(r,"activation"); goto cancel;
            }
        }
    }
    if (e.state!=HOST) {
#ifdef A1_PLANT_G17_visit
        if (e.state==WORK) --*v;
#endif
        A1_WATCH(&record,r,e.state==WORK?6:e.state==CONSTRUCTION?7:
                  primitive?2:!i?3:s->op==LOCAL?8:9);
        a1_record(r,f,&e,&record);
        if (r->fault) goto cancel;
        if (record.failed) {
            if ((!primitive && s->op!=CALL) || (e.state!=PAID && e.state!=AFTER)) {
                r->resource="record storage";
                goto cancel;
            }
#if defined(A1_FAIL_KIND) && A1_FAIL_KIND==2
            if (r->observation==1) {
                r->planted_guard=true;
                fprintf(stderr,"U7 1 %s PAID %llu 1\n",s->site,(unsigned long long)r->prefix);
            }
#endif
            e.state=HOST;
        }
    }
    if (e.state==PAID || e.state==AFTER) {
        size_t destination=s->dest;
#ifdef A1_PLANT_ED1
        if (s->op==LITERAL) { destination=1; A1_OBS(r,"dest-full-t1",f->cells[destination].box!=NULL); }
#endif
        cell *dest=NULL;
        producer *position=NULL;
        size_t idx=0;
        if (s->op==CALL) {
            position=landing(r,f,s);
            if (r->fault) goto cancel;
            if (r->prefix==A1_LIMIT) { fail(r,"commit ordinal"); goto cancel; }
        } else {
            dest=f->cells+destination;
            if (e.box->refs==SIZE_MAX) { fail(r,"retain overflow"); goto cancel; }
            idx=preflight(r,f,destination,i,&position);
            if (idx==SIZE_MAX) goto cancel;
        }
#ifdef A1_PLANT_IX0D
        uint64_t old_formed=r->formed;
#endif
        commit(r,f,&e,dest,idx,k,&record,position);
#ifdef A1_PLANT_IX0D
        if (e.hit) A1_OBS(r,"advance-hit",r->formed==old_formed+1);
#endif
#ifdef A1_PLANT_A14
        if (e.state==AFTER) A1_OBS(r,"interrupt",r->published==r->prefix && dest->box);
#endif
        k=NULL;
    }
    if (e.state==HOST) {
        if (e.box && !e.box->refs) discard(e.box);
        e.box=NULL; forget(k); k=NULL;
    }
    r->stop=e.state; r->cause=e.cause;
    if (!r->pending.data) ++r->published;
    line *send=r->pending.data?&r->pending:e.state==HOST?&r->fallback:&record;
    a1_transport(r,send);
    free(r->pending.data); r->pending=(line){0};
#ifdef A1_PLANT_CP3b
        if (r->prefix==5) {
            cell *saved=f->cells+1;
            ticket *entry=r->im->tickets+saved->index;
            r->current=r->im->nodes[1].parent;
            A1_OBS(r,A1_CONTROL,saved->gen==0 && entry->box && entry->gen==1 && saved->index==f->cells[s->dest].index);
            (void)owner(r,f,saved,1);
            r->current=i;
        }
#endif
cancel:
    if (primitive && e.box && !e.box->refs) discard(e.box);
    forget(k);
    free(record.data); free(e.reads.data);
    return !r->fault && !r->resource && !r->transport_stop && e.state==PAID;
}
bool a1_step(run *r,activation *f,size_t i) { return event_step(r,f,i,false); }
/* The paid event of a self tail call. It needs no new frame, so no depth test. */
bool a1_tail(run *r,activation *f,size_t i) { return event_step(r,f,i,true); }
/* G1 unary entry, G2 closed leaves, G3 ordered binary roles, G4 tree per definition. */
static bool valid(const image *im) {
    if (!im || !im->nodes || !im->profile || !im->definition || !im->binder ||
        im->count<2 || im->count>8000001 || !im->capacity) return false;
    const node *entry=im->nodes;
    if (entry->op!=ENTRY || entry->parent || entry->position || entry->left ||
        entry->right || entry->literal || !entry->occ || strcmp(entry->occ,"entry")) return false;
    for (size_t i=1;i<im->count;++i) {
        const node *p=im->nodes+i;
        if (!p->site || !p->occ || p->op<LOCAL || p->op>SUB ||
            (p->literal!=NULL)!=(p->op==LITERAL)) return false;
        if (p->op>=LET) {
            if (!p->left || p->right!=i-1 || p->left>=p->right) return false;
            const node *a=im->nodes+p->left,*b=im->nodes+p->right;
            if (a->parent!=i || b->parent!=i || a->position!=1 || b->position!=2) return false;
        } else if (p->left || p->right) return false;
        if (p->op==CALL) {
            if (!p->callee || !p->args || !p->formals || !p->arity) return false;
            for (size_t j=0;j<p->arity;++j) {
                size_t child=p->args[j];
                if (!child || child>=i || im->nodes[child].parent!=i ||
                    im->nodes[child].position!=j+1) return false;
            }
        }
        if (!p->parent) {
            if (p->position || (i+1<im->count &&
                !strcmp(p->definition,im->nodes[i+1].definition))) return false;
        } else {
            if (!p->position || p->parent<=i || p->parent>=im->count) return false;
            const node *parent=im->nodes+p->parent;
            if (strcmp(parent->definition,p->definition)) return false;
            if (parent->op==CALL) {
                if (!parent->args || p->position>parent->arity || parent->args[p->position-1]!=i) return false;
            } else if (parent->op<LET || p->position>2 ||
                       (p->position==1?parent->left:parent->right)!=i) return false;
        }
    }
    return true;
}
/* The one scheduled stop of A-1, at a site that has an event. */
static bool valid_schedule(const image *im,const m1_offer *o) {
    if (o->schedule) return !strcmp(o->schedule,"no-external-interruption");
    if (!o->stop_after || !o->stop_cause || !o->stop_definition || !o->stop_occurrence || !o->stop_visit ||
        !o->reading || strcmp(o->stop_after,"before-quote") || !strcmp(o->stop_visit,"0")) return false;
    for (size_t i=0;i<im->count;++i)
        if (im->nodes[i].op!=LET && !strcmp(im->nodes[i].definition,o->stop_definition) &&
            !strcmp(im->nodes[i].occ,o->stop_occurrence)) return true;
    return false;
}
m1_status m1_program_run(const m1_offer *o,FILE *sink,const char **why) {
    const image *im=a1_image();
    run r={.im=im,.o=o,.result=im->projection,.sink=sink};
    m1_status status=M1_INVALID;
    if (!valid(im)) { *why="Admission shape"; return M1_INVALID; }
    if (_setmode(_fileno(sink),_O_BINARY)<0 ||
        strcmp(o->subject_sha256,im->subject) || strcmp(o->profile,im->profile) ||
        strcmp(o->canonical,"K0") || strcmp(o->hash,"H0") ||
        (strcmp(o->observer,"ordinary") && strcmp(o->observer,"linked-exact")) ||
        !valid_schedule(im,o)) {
        fail(&r,"image or offer"); goto done;
    }
    m1_status seeded=seed(&r);
    if (seeded!=M1_OK) {
        if (seeded==M1_INCOMPLETE) r.resource="catalogue storage";
        else fail(&r,"catalogue");
        goto done;
    }
    static char multiple[144]={1};
    unsigned grounds=0; const char *cause=NULL;
    if (!strcmp(o->observer,"linked-exact") && !strcmp(o->select_visit,"0")) {
        ++grounds; cause="visit-zero";
    }
    if (!strcmp(o->observer,"linked-exact")) {
        bool known=false,structural=false;
        for (size_t i=0;i<im->count;++i) {
            const node *s=im->nodes+i;
            if (strcmp(s->definition,o->select_definition)) continue;
            if (!strcmp(o->select_occurrence,"entry")) {
                known=true; structural=strcmp(s->definition,im->definition)!=0;
            } else if (!strcmp(s->occ,o->select_occurrence)) {
                known=true; structural=s->op==LET;
            }
        }
        if (!known || structural) {
            ++grounds; cause=known?"structural-selection":"unknown-occurrence";
        }
    }
    if (!o->work || !o->construction) { ++grounds; cause="missing-required-grant"; }
    if (!r.input) { ++grounds; cause="unadmitted-handle"; }
    bool add_profile=!strcmp(o->profile,"a1-add-pair");
    bool sub_profile=add_profile || !strcmp(o->profile,"b13-pair");
    if (o->reading && !sub_profile) {
        ++grounds; cause="unresolvable-profile";
    } else if (!o->reading && !sub_profile && strcmp(o->profile,"b2-pair") &&
               strcmp(o->profile,"b3-pair") && strcmp(o->profile,"b4-pair") && strcmp(o->profile,"b8-pair")) {
        ++grounds; cause="unknown-profile";
    } else {
#ifndef A1_PLANT_A7
        for (size_t i=1;i<im->count;++i) {
            operation op=im->nodes[i].op;
            if (((op==CALL || op==LET) && !sub_profile && strcmp(o->profile,"b3-pair")) ||
                (op==ADD && !add_profile) || (op==SUB && !sub_profile)) {
                ++grounds; cause="missing-operation-row"; r.missing=i;
            }
        }
#endif
    }
    if (grounds>1) {
        snprintf(multiple,sizeof multiple,"the start has %u pre-entry faults; the pages fix no order among them, so no report is defined",grounds);
        fail(&r,multiple); goto done;
    }
    if (grounds) status=a1_report(&r,cause)?M1_REPORT:M1_INCOMPLETE;
    else status=a1_root(&r);
done:
    live_transport(r.published,r.transport_stop);
    if (r.fault) status=M1_INVALID;
    else if (r.resource || r.transport_stop) {
        status=M1_INCOMPLETE;
#if defined(A1_SEND_RECORD) || (defined(A1_FAIL_KIND) && A1_FAIL_KIND!=2)
        if (r.observation==1) status=M1_INJECTED;
#endif
        r.fault=r.transport_stop?"record transport":r.resource;
    } else if (status==M1_DONE && r.stop==HOST && !r.planted_guard && !r.controlled) {
        status=M1_INCOMPLETE;
        r.fault="memory guard";
    }
    close_run(&r);
    *why=r.fault;
    return status;
}
