#include "a1.h"
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <io.h>

/* The 8 MB source and envelope bound admits at most 32 million input
   bits per value and one extra bit per written sum. All spend is bounded
   by the number of sites times the largest such quote. Grants stay decimal. */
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
static bool seed(run *r) {
    const m1_offer *o=r->o;
    if (o->pool_count>PTRDIFF_MAX/sizeof(block *)) return false;
    r->pool=calloc(o->pool_count?o->pool_count:1,sizeof(block *));
    if (!r->pool) return false;
    const char *input=NULL;
    for (size_t i=0;i<o->admission_count;++i)
        if (!strcmp(o->admissions[i].handle,o->offered)) input=o->admissions[i].reference;
    for (size_t i=0;i<o->pool_count;++i) {
        const char *id=o->pool[i].key;
        m1_nat value={0};
        if (m1_nat_parse(&value,o->pool[i].decimal)!=NAT_OK) return false;
        bool admitted=input && !strcmp(id,input);
        bool root=admitted;
        for (size_t j=1;j<r->im->count;++j) {
            const node *p=&r->im->nodes[j];
            if (p->op==LITERAL && !strcmp(p->literal,id)) root=true;
        }
        key *k=lookup(r,&value)?NULL:make_key(&value,(name){id,0});
        if (!k) { m1_nat_clear(&value); return false; }
        k->next=r->names; r->names=k;
        if (!root) { m1_nat_clear(&value); continue; }
        block *b=allocate_block();
        if (!b) { m1_nat_clear(&value); return false; }
        b->n=value; b->id=k->id; b->refs=1;
        r->pool[i]=b; live_pool_acquire();
        if (m1_nat_width(&value,&b->width)!=NAT_OK) return false;
        if (admitted) r->input=b;
    }
    return !input || r->input;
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
static ticket *owner(run *r,cell *c,size_t index) {
    if (!c->box) { fail(r,a1_empty(index,true)); return NULL; }
    if (c->index>=r->im->capacity) { fail(r,"ticket index"); return NULL; }
    ticket *t=r->im->tickets+c->index;
    if (!t->box) { fail(r,"retired ticket"); return NULL; }
    if (t->gen!=c->gen) { fail(r,"ticket generation"); return NULL; }
    if (t->holder!=c || t->activation!=(c==r->result?0:r->activation)) { fail(r,"holder pair"); return NULL; }
    if (t->box!=c->box) { fail(r,"block comparison"); return NULL; }
    return t;
}
bool a1_release(run *r,size_t i,bool cleanup) {
    cell *c=i==SIZE_MAX?r->result:r->frame+i;
    if (!c->box) return cleanup || fail(r,a1_empty(i,false));
    ticket *t=owner(r,c,i);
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
bool a1_move(run *r,size_t i) {
    cell *src=r->frame+i;
    ticket *t=owner(r,src,i);
    if (!t) return false;
    A1_GUARD(move_empty,if (r->result->box) return fail(r,"full projection destination");)
    *r->result=*src; t->holder=r->result; t->activation=0;
    *src=(cell){0};
    return true;
}
static size_t preflight(run *r,size_t destination) {
    size_t i=0;
    while (i<r->im->capacity && r->im->tickets[i].box) ++i;
    if (i==r->im->capacity) { fail(r,"ticket table"); return SIZE_MAX; }
    (void)destination;
    A1_GUARD(acquisition_empty,if (r->frame[destination].box) { fail(r,a1_full(destination)); return SIZE_MAX; })
    if (r->prefix==A1_LIMIT) { fail(r,"commit ordinal"); return SIZE_MAX; }
    return i;
}
static void commit(run *r,event *e,cell *dst,size_t i,key *k,line *record) {
    ticket *t=r->im->tickets+i;
    if (!e->i) ++r->activation;
    ++r->prefix;
    r->pending=*record;
    *record=(line){0};
    ++r->published;
    *t=(ticket){e->box,dst,r->activation,r->prefix,r->im->visits[e->i],t->gen,false};
    *dst=(cell){e->box,i,t->gen};
    ++e->box->refs; live_acquire();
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
    if (!strcmp(r->o->select_definition,r->im->definition) &&
        !strcmp(r->o->select_occurrence,r->im->nodes[e->i].occ) &&
        !strcmp(r->o->select_visit,"1")) {
        r->sampled=true; r->sample_cost=r->latest; r->sample_spent=r->spent;
    }
}

static bool arith(run *r,event *e,key **reservation) {
    const node *s=r->im->nodes+e->i;
    ticket *l=owner(r,r->frame+s->left,s->left);
    if (!l) return false;
    ticket *right=owner(r,r->frame+s->right,s->right);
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
    r->fallback.length=0;
#ifdef A1_FAIL_KIND
    r->fallback.growth=0;
#endif
    A1_WATCH(&r->fallback,r,1);
    e->state=HOST;
    a1_record(r,e,&r->fallback);
    if (r->fallback.failed) { r->resource="stop record storage"; return false; }
    e->state=PAID;
    /* The full hold replaces the work hold. */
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
bool a1_step(run *r,size_t i) {
    const node *s=r->im->nodes+i;
    uint64_t *v=r->im->visits+i;
    if (*v==A1_LIMIT) return fail(r,"site visit");
    ++*v;
#ifdef A1_OBSERVE
    r->current=i;
#endif
    event e={.i=i,.request={1,0}};
#ifdef A1_PLANT_A17_PAD
    e.trace=r;
#endif
    key *k=NULL;
    line record={0};
    bool primitive=s->op>=ADD;
    if (primitive) {
        if (!arith(r,&e,&k)) goto cancel;
    } else {
        if (s->op==LITERAL) {
            for (size_t j=0;j<r->o->pool_count;++j)
                if (!strcmp(s->literal,r->o->pool[j].key)) e.box=r->pool[j];
        } else if (s->op==ENTRY) e.box=r->input;
        else {
            ticket *root=owner(r,r->frame,0);
            if (!root) goto cancel;
            e.box=root->box;
        }
        if (!e.box) { fail(r,a1_empty(i,true)); goto cancel; }
        if (!a1_at_least(r->o->work,r->spent.w+1)) {
            e.deficit.w=1; e.state=WORK;
        } else if (s->op==ENTRY && r->activation==A1_LIMIT) {
            fail(r,"activation"); goto cancel;
        }
    }
    if (e.state!=HOST) {
        A1_WATCH(&record,r,e.state==WORK?6:e.state==CONSTRUCTION?7:
                  primitive?2:!i?3:s->op==LOCAL?8:9);
        a1_record(r,&e,&record);
        if (record.failed) {
            if (!primitive || (e.state!=PAID && e.state!=AFTER)) {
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
        size_t destination=i;
#ifdef A1_PLANT_ED1
        if (s->op==LITERAL) { destination=1; A1_OBS(r,"dest-full-t1",r->frame[destination].box!=NULL); }
#endif
        cell *dest=r->frame+destination;
        if (e.box->refs==SIZE_MAX) { fail(r,"retain overflow"); goto cancel; }
        size_t idx=preflight(r,destination);
        if (idx==SIZE_MAX) goto cancel;
#ifdef A1_PLANT_IX0D
        uint64_t old_formed=r->formed;
#endif
        commit(r,&e,dest,idx,k,&record);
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
    r->stop=e.state;
    if (!r->pending.data) ++r->published;
    line *send=r->pending.data?&r->pending:e.state==HOST?&r->fallback:&record;
    a1_transport(r,send);
    free(r->pending.data); r->pending=(line){0};
cancel:
    if (primitive && e.box && !e.box->refs) discard(e.box);
    forget(k);
    free(record.data); free(e.reads.data);
    return !r->fault && !r->resource && !r->transport_stop && e.state==PAID;
}
/* G1 unary entry, G2 closed leaves, G3 ordered binary roles, G4 tree. */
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
        if (p->op>=ADD) {
            if (!p->left || p->right!=i-1 || p->left>=p->right) return false;
            const node *a=im->nodes+p->left,*b=im->nodes+p->right;
            if (a->parent!=i || b->parent!=i || a->position!=1 || b->position!=2) return false;
        } else if (p->left || p->right) return false;
        if (i+1==im->count) {
            if (p->parent || p->position) return false;
        } else {
            if ((p->position!=1 && p->position!=2) || p->parent<=i || p->parent>=im->count) return false;
            const node *parent=im->nodes+p->parent;
            if (parent->op<ADD || (p->position==1?parent->left:parent->right)!=i) return false;
        }
    }
    return true;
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
        strcmp(o->schedule,"no-external-interruption")) {
        fail(&r,"image or offer"); goto done;
    }
    if (!seed(&r)) { fail(&r,"catalogue"); goto done; }
    static char multiple[144]={1};
    unsigned grounds=0; const char *cause=NULL;
    if (!strcmp(o->observer,"linked-exact") && !strcmp(o->select_visit,"0")) {
        ++grounds; cause="visit-zero";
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
            if ((op==ADD && !add_profile) || (op==SUB && !sub_profile)) {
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
    if (!r.fault && (r.resource || r.transport_stop)) {
        status=M1_INCOMPLETE;
#if defined(A1_PLANT_TP1) || (defined(A1_FAIL_KIND) && A1_FAIL_KIND!=2)
        if (r.observation==1) status=M1_INJECTED;
#endif
        r.fault=r.transport_stop?"record transport":r.resource;
    } else if (status==M1_DONE && r.stop==HOST && !r.planted_guard) {
        status=M1_INCOMPLETE;
        r.fault="memory guard";
    }
    close_run(&r);
    *why=r.fault;
    return status;
}
