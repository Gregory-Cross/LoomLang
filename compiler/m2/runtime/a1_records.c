#include "a1.h"
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <io.h>
#include <stdlib.h>
#include <string.h>
#ifdef LOOM_A2
/* The most bytes of one record, with its LF. PROVISIONAL. It rests only on the 8,000,000 bytes that the launcher takes from each
   stream: half of them are for one record (S2 5.4). When another comparer replaces that cap, set it again. A stop at it is a limit
   of this tool, with a text of its own, and says nothing about the program's result. */
#ifndef A1_RECORD_BYTES
#define A1_RECORD_BYTES 4000000
#endif
#endif
static void append(line *l, const char *s, size_t n) {
    if (l->failed || !n) return;
#ifdef LOOM_A2
    if (l->limit && n > l->limit - l->length) {
#ifdef LOOM_A4
        a4_note(l->limit_note,A4_LIMIT_RECORD,l->limit_site,l->limit_visit);
#endif
        l->over = l->failed = true; return; } /* before any growth */
#endif
    if (n > (size_t)PTRDIFF_MAX - l->length) { l->failed = true; return; }
    size_t need = l->length + n;
    if (need > l->capacity) {
        size_t cap = l->capacity ? l->capacity : 256;
        while (cap < need && cap <= (size_t)PTRDIFF_MAX / 2) cap *= 2;
        if (cap < need) cap = need;
#ifdef A1_FAIL_KIND
        if (l->witness && ++l->growth==A1_FAIL_AT && !*l->witness) {
            l->failed=true;
            ++*l->witness;
            return;
        }
#endif
        char *p = realloc(l->data, cap);
        if (!p) { l->failed = true; return; }
        l->capacity = cap; l->data = p;
    }
    memcpy(l->data + l->length, s, n); l->length = need;
}
static void put(line *l, const char *s) { append(l, s, strlen(s)); }
static void string(line *l, const char *s) {
    static const char hex[] = "0123456789abcdef";
    put(l, "\"");
    for (const unsigned char *p = (const unsigned char *)s; *p; ++p) {
#ifdef LOOM_A3
        const unsigned char *plain = p;
        while (*p >= 32 && *p != '"' && *p != '\\') ++p; /* nearly every text is one such run, copied at once */
        append(l, (const char *)plain, (size_t)(p - plain));
        if (!*p) break;
#endif
        switch (*p) {
        case '"': put(l, "\\\""); break;
        case '\\': put(l, "\\\\"); break;
        case '\b': put(l, "\\b"); break;
        case '\f': put(l, "\\f"); break;
        case '\n': put(l, "\\n"); break;
        case '\r': put(l, "\\r"); break;
        case '\t': put(l, "\\t"); break;
        default:
            if (*p < 32) {
                char escape[] = {'\\','u','0','0',hex[*p >> 4],hex[*p & 15]};
                append(l, escape, sizeof escape);
            } else append(l, (const char *)p, 1);
        }
    }
    put(l, "\"");
}
static void integer(line *l, size_t n) {
    char text[3 * sizeof n + 1]; size_t i = sizeof text;
    do { text[--i] = (char)('0' + n % 10); n /= 10; } while (n);
    append(l, text + i, sizeof text - i);
}
static void natural(line *l, const m1_nat *n) {
    if (l->failed) return;
    char *s = NULL;
    if (m1_nat_decimal(n, &s) != NAT_OK) { l->failed = true; return; }
    put(l, s); free(s);
}
static void pair(line *l, size_t w, size_t c) {
    put(l,"["); integer(l,w); put(l,","); integer(l,c); put(l,"]");
}

static void refuse(line *l,run *r,const char *why) {
    if (!r->fault) r->fault=why;
    l->failed=true;
}
static void remaining(line *l,run *r,const char *s,size_t spent) {
    if (!spent) { put(l,s); return; }
    size_t length=strlen(s);
    char *t=malloc(length+1);
    if (!t) { l->failed=true; return; }
    memcpy(t,s,length+1);
    for (size_t i=length;i && spent;) {
        int n=t[--i]-'0'-(int)(spent%10); spent/=10;
        if (n<0) { ++spent; n+=10; }
        t[i]=(char)('0'+n);
    }
    if (spent) refuse(l,r,"record balance");
    size_t j=0; while (j+1<length && t[j]=='0') ++j;
    put(l,t+j); free(t);
}
#define P(x) put(l,(x))
#define S(x) string(l,(x))
#define N(x) integer(l,(x))
/* Was the content of a formed value there before? Only a record of E1 and E2 says it. In E3 a name is the place of the value
   in the order of forming, and equal contents can be read off the contents themselves. */
#ifdef LOOM_A3
#define HIT(before) P(before)
#else
#define HIT(before) do { P(before ",\"interned\":"); P(e->hit?"true":"false"); } while (0)
#endif
static void available(line *l,run *r,pair_t d) {
    P("["); remaining(l,r,r->o->work,d.w); P(","); remaining(l,r,r->o->construction,d.c); P("]");
}
#ifdef LOOM_A4
/* The two parts of a request or a deficit of an event. A certified stop has no number for the work. */
static void parts(line *l,const event *e,pair_t q,bool unknown) {
    P("["); if (e->certified) P("null"); else N(q.w); P(","); if (unknown) P("null"); else N(q.c); P("]");
}
#else
#define parts(l,e,q,unknown) amount(l,q,unknown)
#endif
static void amount(line *l,pair_t q,bool unknown) {
    P("["); N(q.w); P(","); if (unknown) P("null"); else N(q.c); P("]");
}
static void ref(line *l,const block *b) {
    if (!b) { l->failed=true; return; }
#ifdef LOOM_A2
    if (b->id.pool && b->id.formed==A1_BUILTIN) { P("[\"builtin\","); S(b->id.pool); P("]"); } else
#endif
#ifdef LOOM_A3
    if (b->id.pool && b->id.formed==A1_CANONICAL) { P("[\"canonical\","); S(b->id.pool); P("]"); } else
#endif
    if (b->id.pool) S(b->id.pool);
    else { P("[\"formed\","); N(b->id.formed); P("]"); }
}
static const char *op(operation n) {
    static const char *const labels[]={"entry","local","literal","call","let","add","sub"
#ifdef LOOM_A2
        ,"compare"
#ifdef LOOM_A4
        ,"mul","divmod","shl","shr","and","or","xor"
#endif
        ,"tuple","get","length","case"
#endif
    };
    return labels[n];
}
static void loc(line *l,const node *p) {
    P("\"definition\":"); S(p->definition); P(",\"occurrence\":"); S(p->occ);
    P(",\"site\":"); S(p->site);
}
static void paid(line *l,run *r,const activation *f,size_t i,uint64_t ordinal,uint64_t visit) {
    P("{\"activation\":"); N(i?f->number:r->activation+1); P(",\"commit_ordinal\":"); N(ordinal); P(","); loc(l,r->im->nodes+i);
    P(",\"visit\":"); N(visit); P("}");
}
static const cell *destination(const run *r,const activation *f,size_t site) {
    return f->cells+r->im->nodes[site].dest;
}
#ifdef LOOM_A3
#define A1_ORIGIN_PRINTER
#include "a1_analysis.h"
#define A1_RULE_BINDER
#include "a1_rules.h"
#endif
static void completed(line *l,run *r,const activation *f,size_t i,size_t pos,bool primitive) {
    const cell *c=destination(r,f,i);
    if (!c->box || c->index>=r->im->capacity) { refuse(l,r,"record cell"); return; }
    if (!a1_live(r,c->box,a1_cell_full(f->call,r->im->nodes[i].dest)+sizeof "full destination","record")) { l->failed=true; return; }
    const ticket *t=r->im->tickets+c->index;
#ifdef LOOM_A3
    P("{"); supplier(l,r,f,t,"");
#else
    P("{\"paid_event\":"); paid(l,r,f,t->site,t->ordinal,t->visit);
#endif
    P(",\"position\":"); N(pos); P(",\"reference\":"); ref(l,c->box);
    if (primitive) { P(",\"site\":{"); loc(l,r->im->nodes+i); P("}"); }
    P("}");
}
#ifdef LOOM_A2
/* The first n fields of a tuple, as the price counts them: a natural's width, and 1 for a tuple. */
static void contributions(line *l,run *r,const activation *f,const node *p,size_t n) {
    P("\"contribution_reads\":[");
    for (size_t j=0;j<n;++j) {
        const block *b=destination(r,f,p->args[j])->box;
        if (!b) { refuse(l,r,"record cell"); return; }
        if (j) P(",");
        P("{\"access\":\"argument-contribution\",\"contribution\":"); N(b->width);
        P(",\"phase\":\"OperandObtained\",\"position\":"); N(j+1); P(",\"reference\":"); ref(l,b); P("}");
    }
    P("]");
}
#endif
static void pending_site(line *l,run *r,const activation *f,const node *p,const node *child,bool primitive) {
    P("{\"activation\":"); N(f->number); P(",\"child\":"); S(child->occ); P(",\"completed\":[");
    bool comma=false;
    for (size_t j=0;j+1<child->position;++j) {
#ifdef LOOM_A2
        size_t site=p->args[j];
#else
        size_t site=primitive?p->left:p->args[j];
#endif
        if (!destination(r,f,site)->box) continue;
        if (comma) P(",");
        completed(l,r,f,site,j+1,primitive);
        comma=true;
    }
#ifdef LOOM_A2
    P("]");
    if (A1_SLOTTED(p->op)) { P(","); contributions(l,r,f,p,child->position-1); }
    P(",\"definition\":"); S(p->definition);
#else
    P("],\"definition\":"); S(p->definition);
#endif
    if (primitive) { P(",\"event\":"); S(op(p->op)); }
    P(",\"occurrence\":"); S(p->occ); P(",\"position\":"); N(child->position);
    P(",\"site\":"); S(p->site);
    if (!primitive) { P(",\"target\":"); S(p->callee); }
    P("}");
}
#ifdef LOOM_A2
/* The three lists of sites that wait for this one, and the list of an operation. The first two are the values of `primitive`. */
enum { CALLS,PRIMITIVES,TUPLES,NOWHERE };
static unsigned waits(operation n) {
#ifdef LOOM_A3
    if (n>=ANALYSIS) return NOWHERE; /* an analysis waits in lines of its own, and the rules never wait */
#endif
    return n==CALL?CALLS:A1_SLOTTED(n)?TUPLES:n>=ADD?PRIMITIVES:NOWHERE;
}
static void pending(line *l,run *r,const activation *f,size_t site,unsigned primitive,bool always) {
#else
static void pending(line *l,run *r,const activation *f,size_t site,bool primitive,bool always) {
#endif
    const node *nodes=r->im->nodes;
    bool opened=!primitive || always,comma=false;
    if (opened) P(primitive?",\"pending_primitives\":[":",\"pending_arguments\":[");
    /* Traverse callers first. Each caller resumes at the call that entered its
       callee, so only the lexical ancestors of that call are pending there. */
#ifdef LOOM_A3
    /* Up once, to leave the way down in each frame. */
    const activation *frame=f;
    for (;frame->caller;frame=frame->caller) frame->caller->inner=(activation *)frame;
    for (;;frame=frame->inner) {
        const node *at=nodes+(frame==f?site:A1_WAITING(frame->inner));
#else
    const activation *previous=NULL;
    while (previous!=f) {
        const activation *frame=f;
        const node *at=nodes+site;
        while (frame->caller!=previous) {
            at=nodes+frame->call;
            frame=frame->caller;
        }
#endif
#ifdef LOOM_A3
        /* The outermost form that waits, then the next one below it: each search goes up from the call. So a frame costs its nesting once
           for each form that is printed and once more, not the square of its nesting. */
        for (const node *above=NULL,*p;;above=p) {
            const node *child=NULL;
            p=NULL;
            for (const node *q=at;q->parent && nodes+q->parent!=above;q=nodes+q->parent)
                if (waits(nodes[q->parent].op)==primitive) { p=nodes+q->parent; child=q; }
            if (!p) break;
            if (!opened) { P(primitive==TUPLES?",\"pending_construction\":[":",\"pending_primitives\":["); opened=true; }
            if (comma) P(",");
            pending_site(l,r,frame,p,child,primitive);
            comma=true;
        }
#else
        const node *p=at;
        while (p->parent) p=nodes+p->parent;
        while (p!=at) {
            const node *child=at;
            while (nodes+child->parent!=p) child=nodes+child->parent;
#ifdef LOOM_A2
            if (primitive==TUPLES && A1_SLOTTED(p->op) && !opened) { P(",\"pending_construction\":["); opened=true; }
            if (waits(p->op)==primitive) {
#else
            if (primitive?(p->op==ADD || p->op==SUB):p->op==CALL) {
#endif
                if (!opened) { P(",\"pending_primitives\":["); opened=true; }
                if (comma) P(",");
                pending_site(l,r,frame,p,child,primitive);
                comma=true;
            }
            p=child;
        }
#endif
#ifdef LOOM_A3
        if (frame==f) break;
#else
        previous=frame;
#endif
    }
    if (opened) P("]");
}
#ifndef LOOM_A4 /* E4 shows the digits as ranges */
void a1_bit(void *data,unsigned pos,size_t i,unsigned v) {
    A1_NO_LINE();
    event *e=data; line *l=&e->reads;
#ifdef LOOM_A2
    l->limit=A1_RECORD_BYTES; /* the event's record holds this text whole, so a longer one ends the run at that record anyway */
#endif
#ifdef A1_PLANT_A17_PAD
    if (pos==2 && i>=e->q.b) A1_OBS(e->trace,"extra-right",i==e->trace->observation && !v);
#endif
    if (l->length) P(",");
    P("{\"digit\":"); N(v); P(",\"index\":"); N(i); P(",\"position\":"); N(pos);
    P(",\"reference\":"); ref(l,pos==1?e->x:e->y);
#ifdef LOOM_A2
    if (e->route==ORDERED) P(",\"sweep\":\"compare\"");
#endif
    P("}");
}
#endif
static void price(line *l,event *e,bool add) {
    a1_quote q=e->q;
#ifdef A1_PLANT_A18
    P("\"natural_sum_price\":");
#else
    P(add?"\"natural_add_price\":" : "\"natural_sub_price\":");
#endif
    (void)add;
    P("{\"R\":"); N(q.R); P(",\"T\":"); N(q.T); P(",\"left_width\":"); N(q.a);
    P(",\"m\":"); N(q.m); P(",\"p\":"); N(q.p); P(",\"right_width\":"); N(q.b);
    P(",\"work\":"); N(q.w); P("},\"operand_headers\":[");
    for (unsigned i=1;i<=2;++i) {
        block *b=i==1?e->x:e->y;
        P("{\"access\":\"operand-header\",\"contribution\":"); N(b->width);
        P(",\"kind\":\"natural\",\"phase\":\"Quote\",\"position\":"); N(i);
        P(",\"reference\":"); ref(l,b); P(",\"width\":"); N(b->width); P(i==1?"},":"}");
    }
    P("],");
}
#ifdef LOOM_A2
/* Where the records of edition E3 spell a thing in another way, the printer asks here and nowhere else. */
#ifdef LOOM_A4
static bool third(const run *r) { (void)r; return true; } /* E4 spells them as E3 does */
#else
static bool third(const run *r) { return r->im->edition==3; }
#endif
static const char *hold_name(const run *r) { return third(r)?"FullHold":"Hold"; } /* of an event with one hold */
/* The headers that a quote reads when an operand can be of any kind. */
static void headers(line *l,const run *r,const event *e,const node *p) {
    P("\"operand_headers\":[");
    for (unsigned i=1;i<=p->arity;++i) {
        const block *b=i==1?e->x:e->y;
        if (i>1) P(",");
        P("{\"access\":\"operand-header\",");
        if (e->route==MEASURED) { P("\"arity\":"); N(b->arity); P(","); }
        if (b->kind==A1_CASE && !third(r)) { P("\"builtin_none\":"); P(b==r->none?"true,":"false,"); }
        P("\"contribution\":"); N(b->width);
        P(",\"kind\":"); S(b->kind==A1_NATURAL?"natural":b->kind==A1_TUPLE?"tuple":"case");
        P(",\"phase\":\"Quote\",\"position\":"); N(i); P(",\"reference\":"); ref(l,b);
        if (b->kind==A1_NATURAL) { P(",\"width\":"); N(b->width); }
        P("}");
    }
    P("],");
}
/* What a get learns under its hold: the index, if its value was read, and whether the tuple has that slot. */
static void position_check(line *l,const event *e) {
    P("{\"accesses\":[");
    if (e->read) {
        P("{\"access\":\"index-value\",\"phase\":\"PositionCheck\",\"position\":2,\"reference\":"); ref(l,e->y);
        P(",\"value\":"); N(e->index); P("}");
    }
    P("],\"arity\":"); N(e->x->arity); P(",\"in_range\":"); P(e->route==IN_RANGE?"true":"false");
    P(",\"index\":"); ref(l,e->y); P(",\"phase\":\"PositionCheck\",\"tuple\":"); ref(l,e->x); P("},");
}
/* The result of a get or a length: which block, where it comes from, and by which route. */
static void selection_publication(line *l,const event *e,bool stage) {
    P("{\"accesses\":[");
    if (e->route==IN_RANGE) {
        P("{\"access\":\"field-slot\",\"index\":"); N(e->index); P(",\"obtained_reference\":"); ref(l,e->box);
        P(",\"phase\":\"Stage\",\"position\":1,\"reference\":"); ref(l,e->x); P("}");
    }
    P("]");
    if (e->route==MEASURED) { P(",\"arity\":"); N(e->x->arity); HIT(""); }
    if (stage) P(",\"phase\":\"Stage\"");
    P(",\"reference\":"); ref(l,e->box); P(",\"result_source\":{\"kind\":");
    S(e->route==IN_RANGE?"field-slot":e->route==MEASURED?"arity":"admitted-none"); P(",\"reference\":"); ref(l,e->box); P("},\"route\":");
    S(e->route==IN_RANGE?"in-range":e->route==OUT_OF_RANGE?"out-of-range":e->route==MEASURED?"tuple":"wrong-kind");
    if (e->route==MEASURED) { P(",\"width\":"); N(e->box->width); }
    P("}");
}
#ifdef LOOM_A3
#define A1_CASE_PRINTER
#include "a1_case.h"
#endif
#ifdef LOOM_A4
static void domain(line *,bool,size_t,size_t);
#define A4_PRINTER
#include "a4_event.h"
#endif
#define A1_ORDER_PRINTER
#include "a1_order.h"
static void wrong_kind_price(line *l,const event *e,bool add) {
    size_t x=e->x->width,y=e->y->width;
    P(add?",\"wrong_kind_add_price\":":",\"wrong_kind_sub_price\":");
    P("{\"R\":0,\"T\":0,\"alpha\":"); N(x+y); P(",\"contributions\":"); pair(l,x,y);
    P(",\"gamma\":1,\"route\":\"wrong-kind\"}");
}
#endif
static void domain(line *l,bool interval,size_t lo,size_t hi) {
    if (interval) {
        P("{\"kind\":\"interval\",\"lower\":"); N(lo); P(",\"upper\":"); N(hi); P("}");
    } else {
        P("{\"kind\":\"set\",\"members\":["); N(lo);
        if (lo!=hi) { P(","); N(hi); }
        P("]}");
    }
}
static void evidence(line *l,run *r,event *e,const node *p) {
    size_t lo=e->deficit.c,hi=a1_short(r->o->construction,r->spent.c+e->q.hi);
    P(",\"size_pass\":\"unreached\",\"width_evidence\":{\"classification\":");
    S(!hi?"sufficient":lo?"short":"undetermined");
    P(",\"deficit_image\":"); domain(l,e->q.interval,lo,hi);
    P(",\"exact_deficit\":"); if (lo==hi) N(lo); else P("null");
    P(",\"exact_width\":"); if (e->unknown_c) P("null"); else N(e->q.lo);
    P(",\"minimum\":"); N(lo); P(",\"possible_widths\":"); domain(l,e->q.interval,e->q.lo,e->q.hi);
    P(",\"symbolic_deficit\":{\"C\":"); remaining(l,r,r->o->construction,r->spent.c);
    P(",\"definition\":"); S(p->definition); P(",\"expression\":");
    S(p->op==ADD?"max(0,bits(left+right)-C)":"max(0,bits(max(left-right,0))-C)");
    P(",\"occurrence\":"); S(p->occ); P(",\"operands\":["); ref(l,e->x); P(","); ref(l,e->y);
    P("],\"price_row\":"); S(op(p->op)); P(",\"profile\":"); S(r->o->profile);
    P(",\"site\":"); S(p->site); P(",\"visit\":"); N(r->im->visits[e->i]); P("}}");
}
#ifdef LOOM_A2
static void tuple_publication(line *l,event *e,bool stage) {
    const block *b=e->box;
    P("{\"header\":{\"arity\":"); N(b->arity); HIT(",\"kind\":\"tuple\"}");
    if (stage) P(",\"phase\":\"Stage\"");
    P(",\"reference\":"); ref(l,b); P(",\"slots\":[");
    for (size_t j=0;j<b->arity;++j) { if (j) P(","); ref(l,b->slot[j]); }
    P("]}");
}
#endif
static void publication(line *l,run *r,const activation *f,event *e,const node *p,bool stage) {
#ifdef LOOM_A2
#ifdef LOOM_A3
    if (p->op==CASE) { case_publication(l,r,e,stage); return; }
#endif
    if (e->route==FORMING) { tuple_publication(l,e,stage); return; }
#ifdef LOOM_A4
    if (e->divided) { division_publication(l,e,stage); return; }
    if (e->route==PARTED) { zero_publication(l,e,stage); return; }
#endif
    if (e->route==ORDERED) { order_publication(l,e,stage); return; }
    if (A1_HEADERS(e) && p->op>TUPLE) { selection_publication(l,e,stage); return; }
#endif
    P("{");
    if (p->op==ENTRY || p->op==CALL) {
        bool call=p->op==CALL;
        size_t arity=call?p->arity:1;
        P("\"activation\":"); N(r->activation+1); P(",\"bindings\":[");
        for (size_t j=0;j<arity;++j) {
            if (j) P(",");
            P("{\"binder\":"); S(call?p->formals[j]:r->im->binder);
            P(",\"bound_by_commit\":"); N(r->prefix+1);
            P(",\"reference\":"); ref(l,call?destination(r,f,p->args[j])->box:e->box);
            P("}");
        }
        P("],\"definition\":"); S(call?p->callee:p->definition); if (stage) P(",\"phase\":\"Stage\"");
    } else {
        if (A1_ARITHMETIC(e)) {
#ifdef LOOM_A4
            P("\"binary_digits\":\"");
#else
            P("\"accesses\":[{\"access\":\"natural-payload\",\"phase\":\"Stage\",\"position\":1,\"reference\":");
            ref(l,e->x); P("},{\"access\":\"natural-payload\",\"phase\":\"Stage\",\"position\":2,\"reference\":");
            ref(l,e->y); P("}],\"binary_digits\":\"");
#endif
            for (size_t i=e->box->width;i--;) P(((e->box->n.limbs[i/32]>>(i%32))&1u)?"1":"0");
#ifdef LOOM_A4
            P("\","); digit_ranges(l,e,A4_ROW(p->op)); P(",\"natural\":");
#else
            HIT("\""); P(",\"natural\":");
#endif
            natural(l,&e->box->n); P(",");
        }
#ifdef LOOM_A2
        if (e->route==WRONG_KIND) P("\"construction\":0,");
#endif
        if (stage) P("\"phase\":\"Stage\",");
        P("\"reference\":"); ref(l,e->box);
        if (A1_ARITHMETIC(e)) { P(",\"width\":"); N(e->box->width); }
    }
    P("}");
}
/* The line of a stop is ready before the hold, and the line of the payment says much of it again, letter for letter. Such a part is written once
   and then copied. `ready` is the stop's line while the line of the payment is made, else NULL. */
#ifdef LOOM_A3
static bool repeated(line *l,const line *ready,unsigned k) {
    if (ready) append(l,ready->data+ready->part[k].from,ready->part[k].to-ready->part[k].from);
    else l->part[k].from=l->length;
    return ready!=NULL;
}
#define ONCE(k) if (!repeated(l,ready,k)) {
#define END(k) l->part[k].to=l->length; }
#define READY ,const line *ready
#else /* the images of the editions before stay as they are */
#define ONCE(k) {
#define END(k) }
#define READY
#endif
static void fragments(line *l,run *r,activation *f,event *e,const node *p,pair_t after READY) {
    ONCE(0)
#ifdef LOOM_A2
    if (A1_PAIRED(e)) {
        P("[{");
        if (e->route==ORDERED) order_price(l,e);
#ifdef LOOM_A4
        if (e->route==PARTED) row_price(l,e,p);
#endif
        if (A1_HEADERS(e)) headers(l,r,e,p);
        else { P("\"arity\":"); N(p->arity); P(","); contributions(l,r,f,p,p->arity); P(","); }
        P("\"phase\":\"Quote\",\"requested\":"); amount(l,e->request,false); P("},{");
        if (e->state!=WORK || third(r)) { P("\"construction_affordable\":"); P(e->deficit.c?"false,":"true,"); }
        P("\"phase\":\"PairCheck\",\"work_affordable\":"); P(e->state==WORK?"false}":"true}");
        if (e->state==WORK || e->state==CONSTRUCTION) { P("]"); return; }
        P(",{\"pair\":"); amount(l,e->request,false); P(",\"phase\":"); S(hold_name(r));
    } else {
#endif
#ifdef LOOM_A4
    P("[{");
    if (A4_ROW(p->op)) { row_price(l,e,p); if (e->route==ARITHMETIC) headers(l,r,e,p); }
    else if (A1_ARITHMETIC(e)) price(l,e,p->op==ADD);
#else
    P("[{"); if (A1_ARITHMETIC(e)) price(l,e,p->op==ADD);
#endif
#ifdef LOOM_A2
    if (A1_HEADERS(e) && p->op==COMPARE) order_price(l,e);
    if (A1_HEADERS(e)) headers(l,r,e,p);
#endif
    P("\"phase\":\"Quote\"");
    if (p->op==CALL) {
        P(",\"prepayment\":[");
        for (size_t j=0;j<p->arity;++j) {
            if (j) P(",");
#ifdef LOOM_A3
            prepaid(l,r,f,p->args[j],j+1);
#else
            completed(l,r,f,p->args[j],j+1,false);
#endif
        }
        P("]");
    }
#ifdef LOOM_A2
    P(",\"requested\":"); parts(l,e,e->request,A1_ARITHMETIC(e));
#ifdef LOOM_A4
    if (A4_ROW(p->op)) {} else
#endif
    if (A1_WRONG_SUM(e,p) && p->op!=COMPARE) wrong_kind_price(l,e,p->op==ADD);
#else
    P(",\"requested\":"); amount(l,e->request,e->x!=NULL);
#endif
    P("},{\"affordable\":"); P(e->state==WORK?"false":"true"); P(",\"phase\":\"WorkCheck\"");
    if (e->state==WORK) {
#ifdef LOOM_A4
        if (A4_ROW(p->op)) { if (e->route==ARITHMETIC) row_evidence(l,r,e,p); } else
#endif
        if (A1_ARITHMETIC(e)) evidence(l,r,e,p);
        P("}]"); return;
    }
    P("},{\"pair\":");
    if (A1_ARITHMETIC(e)) {
        pair(l,e->request.w,0); P(",\"phase\":\"WorkHold\",\"unreserved\":");
        available(l,r,(pair_t){r->spent.w+e->request.w,r->spent.c});
#ifdef LOOM_A4
        P("}");
        if (!e->beyond) { P(",{\"construction\":"); N(e->request.c); P(","); digit_ranges(l,e,0); P(",\"phase\":\"SizePass\""); if (p->op==DIVMOD) part_widths(l,e); P("}"); }
#else
        P("},{\"construction\":"); N(e->request.c); P(",\"digit_reads\":[");
        append(l,e->reads.data,e->reads.length);
        P("],\"phase\":\"SizePass\"}");
#endif
        if (e->state==CONSTRUCTION) {
            P(",{\"affordable\":false,\"deficit\":"); N(e->deficit.c);
            P(",\"phase\":\"ConstructionCheck\"},{\"pair\":"); pair(l,e->request.w,0);
            P(",\"phase\":\"Release\"}]"); return;
        }
        P(",{\"pair\":"); amount(l,e->request,false); P(",\"phase\":\"FullHold\",\"replaces\":"); pair(l,e->request.w,0);
    }
#ifdef LOOM_A2
    else { amount(l,e->request,false); P(",\"phase\":"); S(A1_WRONG_SUM(e,p)?"FullHold":hold_name(r)); }
    }
#else
    else P("[1,0],\"phase\":\"Hold\"");
#endif
    P(",\"unreserved\":"); available(l,r,after); P("},");
    END(0)
    if (e->state==HOST) {
        P("{\"after\":\"hold\",\"cause\":"); S(e->cause); P(",\"outstanding\":"); amount(l,e->request,false);
        P(",\"phase\":\"HostStop\"},{\"pair\":"); amount(l,e->request,false); P(",\"phase\":\"Release\"}]"); return;
    }
#ifdef LOOM_A2
    if (e->route==IN_RANGE || e->route==OUT_OF_RANGE) position_check(l,e);
#endif
    publication(l,r,f,e,p,true); P(",{\"debit\":"); amount(l,e->request,false);
    P(",\"paid_event\":"); paid(l,r,f,e->i,r->prefix+1,r->im->visits[e->i]); P(",\"phase\":\"Commit\",\"publication\":");
    publication(l,r,f,e,p,false); P("}]");
}

static void reading(line *l,const m1_offer *o) {
    if (o->reading) { P(",\"reading\":"); S(o->reading); }
}
/* E3 has no reading, and its records say where a start or a fault is as those with a reading do. */
#ifdef LOOM_A3
#define LOCATED(o) ((void)(o),true)
/* The three built-in choices are in the order of their names, and so are the others. This is the order of all of them. */
static void choices(line *l,const image *im) {
    size_t i=0,j=A1_BUILT_IN;
    P("{");
    while (i<A1_BUILT_IN || j<im->choice_count) {
        bool first=j==im->choice_count || (i<A1_BUILT_IN && strcmp(im->choices[i].name,im->choices[j].name)<0);
        const m1_choice *c=im->choices+(first?i++:j++);
        if (i+j>A1_BUILT_IN+1) P(",");
        S(c->name); P(":"); P(c->count);
    }
    P("}");
}
#else
#define LOCATED(o) ((o)->reading)
#endif
static void context(line *l,run *r) {
    const m1_offer *o=r->o;
    P("{\"admission\":"); S(o->admission); P(",\"admission_map\":"); S(o->admission_map);
    if (LOCATED(o)) { P(",\"admitted_input\":"); ref(l,r->input); }
    P(",\"build\":"); S(o->build);
#ifdef LOOM_A3
    if (r->zero) P(",\"canonical_zero\":[\"canonical\",\"natural-zero\"]");
    P(",\"choices\":"); choices(l,r->im);
#endif
    P(",\"descriptors\":{\"canonical\":"); S(o->canonical);
    P(",\"hash\":"); S(o->hash); P(",\"profile\":"); S(o->profile); P("}");
    if (LOCATED(o)) { P(",\"entry\":"); S(r->im->definition); }
    P(",\"export\":"); S(o->export_name);
    if (LOCATED(o)) { P(",\"grant\":{\"C\":"); P(o->construction); P(",\"W\":"); P(o->work); P("}"); }
#ifdef LOOM_A3
    /* Every definition by rules in an image has a head of variables only, so no call can be unmatched. */
#ifdef LOOM_A4
    {
#else
    if (!strcmp(o->profile,"a3b-pair")) {
#endif
        P(",\"meaning_manifest\":{\"head_coverage\":{");
        for (size_t n=0;n<r->im->ruled_count;++n) { if (n) P(","); S(r->im->nodes[r->im->ruled[n]].definition); P(":\"all-variable-head\""); }
        P("},\"possible_effects\":[]}");
    }
#endif
    P(",\"offered\":["); S(o->offered); P("],\"program\":"); S(o->program); reading(l,o);
    P(",\"schedule\":");
    if (o->schedule) S(o->schedule);
    else {
        P("{\"after\":"); S(o->stop_after); P(",\"cause\":"); S(o->stop_cause); P(",\"selection\":[");
        S(o->stop_definition); P(","); S(o->stop_occurrence); P(","); P(o->stop_visit); P("]}");
    }
    P(",\"scope\":"); S(o->scope);
    P(",\"selection\":["); S(o->select_definition); P(","); S(o->select_occurrence); P(","); P(o->select_visit); P("]}");
}
static const char *axis(run *r,outcome state) {
    (void)r;
#ifdef A1_PLANT_A5
    if (r->construction_first) return "construction";
    return state==WORK?"work":"construction";
#elif defined(A1_PLANT_A6)
    (void)state; return "work";
#else
    return state==WORK?"work":"construction";
#endif
}
#ifdef LOOM_A3
#define MARK(at) (l->at=l->length)
#else
#define MARK(at) ((void)0)
#endif
void a1_record(run *r,activation *f,event *e,line *l) {
    A1_NO_LINE();
    const m1_offer *o=r->o;
    const node *p=r->im->nodes+e->i;
    bool ok=e->state==PAID || e->state==AFTER;
    pair_t debit=ok?e->request:(pair_t){0};
    pair_t settled={r->spent.w+debit.w,r->spent.c+debit.c};
    pair_t tentative={r->spent.w+e->request.w,r->spent.c+e->request.c};
#ifdef LOOM_A3
    const line *ready=ok && e->lined?&r->fallback:NULL;
#endif
    const char *phase=ok?"Commit":e->state==WORK?"WorkCheck":e->state==CONSTRUCTION?"ConstructionCheck":"HostStop";
#ifdef LOOM_A2
    bool paired=A1_PAIRED(e);
    if (paired && (e->state==WORK || e->state==CONSTRUCTION)) phase="PairCheck";
    l->limit=A1_RECORD_BYTES;
    A4_LINE(r,l,e->i,r->im->visits[e->i]);
#endif
    P("{\"activation\":"); if (e->i) N(f->number); else P("null"); P(",\"attempted_debit\":");
    if (ok) amount(l,debit,false); else P("null");
    ONCE(1) P(",\"balances_before\":"); available(l,r,r->spent); P(",\"batch\":"); S(o->batch); END(1)
    P(",\"committed_pair\":"); amount(l,settled,false);
    P(",\"committed_prefix_after\":"); N(r->prefix+ok); P(",\"committed_prefix_before\":"); N(r->prefix);
    P(",\"debit_attempted\":"); P(ok?"true":"false"); P(",\"deficits\":");
    if (e->before) P("null"); else parts(l,e,e->deficit,e->unknown_d);
    P(",\"definition\":"); S(p->definition); P(",\"event\":"); S(op(p->op));
    P(",\"event_debit\":"); amount(l,debit,false); P(",\"fragments\":");
#ifdef LOOM_A3
    if (e->before) P("[]"); else fragments(l,r,f,e,p,tentative,ready);
#else
    if (e->before) P("[]"); else fragments(l,r,f,e,p,tentative);
#endif
    P(",\"held_account\":[],\"holds_consumed\":["); if (ok) amount(l,debit,false);
    P("],\"holds_reached\":[");
    if (e->state!=WORK && !e->before) {
        if (A1_ARITHMETIC(e)) { pair(l,e->request.w,0); if (e->state!=CONSTRUCTION) P(","); }
        if (e->state!=CONSTRUCTION) amount(l,e->request,false);
    }
    P("],\"holds_released\":[");
    if (e->state==HOST && !e->before) amount(l,e->request,false);
#ifdef LOOM_A2
    if (!paired)
#endif
    if (e->state==CONSTRUCTION) pair(l,e->request.w,0);
    P("],\"initial\":"); available(l,r,(pair_t){0}); P(",\"kind\":\"private-event\",\"latest_debit\":");
    amount(l,ok?debit:r->latest,false);
    ONCE(2)
    P(",\"observer\":"); S(o->observer); P(",\"occurrence\":"); S(p->occ);
    P(",\"outstanding\":[0,0]");
    pending(l,r,f,e->i,false,false);
#ifdef LOOM_A2
    pending(l,r,f,e->i,TUPLES,false);
#endif
    if (e->before) P(",\"pending_loops\":[]");
    pending(l,r,f,e->i,true,e->before);
    END(2)
    P(",\"phase\":"); S(phase);
#ifdef LOOM_A2
#ifdef LOOM_A4
    if (A4_ROW(p->op) && !e->before) row_primitive(l,e,p,ok); else
#endif
    if (e->route==ORDERED) order_primitive(l,e,ok);
    else if (A1_WRONG_SUM(e,p) && ok) {
        P(",\"primitive\":{\"position_check\":\"unreached\",\"result_source\":{\"kind\":\"admitted-none\",\"reference\":"); ref(l,e->box);
        P("},\"route\":\"wrong-kind\"}");
    } else if (A1_ARITHMETIC(e) || A1_WRONG_SUM(e,p)) {
#else
    if (A1_ARITHMETIC(e)) {
#endif
        P(",\"primitive\":{\"position_check\":\"unreached\",\"result_source\":");
#ifdef LOOM_A3
        /* A scheduled stop under the full hold names the route, as the evaluator does. The memory guard's own line doesn't. */
        if (A1_ARITHMETIC(e) && e->state==HOST && r->o->stop_cause && e->cause==r->o->stop_cause) {
            P("\"unreached\",\"route\":"); S(p->op==ADD?"natural-add":"natural-sub"); P("}");
        } else
#endif
        if (!ok) P("\"unreached\",\"route\":\"unreached\"}");
        else {
            P("{\"kind\":"); S(p->op==ADD?"constructed-sum":"constructed-difference");
            P(",\"reference\":"); ref(l,e->box); P("},\"route\":"); S(p->op==ADD?"natural-add":"natural-sub"); P("}");
        }
    }
    reading(l,o); P(",\"request_prefix\":[],\"requested\":");
#ifdef LOOM_A4
    if (e->before) P("null"); else parts(l,e,e->request,e->unknown_c);
#else
    if (e->before) P("null"); else amount(l,e->request,e->unknown_c);
#endif
    P(",\"settled\":"); available(l,r,settled);
    ONCE(3)
    P(",\"site\":"); S(p->site); P(",\"source\":{");
#ifdef LOOM_A2
    if (p->op>=ADD) {
#ifdef LOOM_A3
        if (p->op==CASE) { tag_members(l,r,p->choice,p->alternative); P(","); }
#endif
        P("\"operands\":[");
        for (size_t j=0;j<p->arity;++j) { if (j) P(","); completed(l,r,f,p->args[j],j+1,true); }
        P("]");
    } else
#else
    if (p->op>=ADD) {
        P("\"operands\":["); completed(l,r,f,p->left,1,true); P(","); completed(l,r,f,p->right,2,true); P("]");
    } else
#endif
    if (p->op==CALL) {
        P("\"child_sites\":[");
        for (size_t j=0;j<p->arity;++j) {
            if (j) P(",");
            S(r->im->nodes[p->args[j]].occ);
        }
        P("],\"formals\":[");
        for (size_t j=0;j<p->arity;++j) {
            if (j) P(",");
            S(p->formals[j]);
        }
        P("],\"target\":"); S(p->callee);
    } else {
#ifdef LOOM_A3
        bool arm=p->binder_site && (arm_source(l,r,f,p) || rule_source(l,r,f,p));
        if (arm) {}
        else
#endif
        if (p->op==LITERAL) { P("\"literal\":"); S(p->literal); }
        else if (p->binder_site) {
            const node *binder=r->im->nodes+p->binder_site;
            const ticket *t=r->im->tickets+f->cells[p->binding].index;
            P("\"activation\":"); N(f->number); P(",\"binder\":"); S(binder->site);
#ifdef LOOM_A3
            P(",\"bound_at_prefix\":"); N(t->bound); P(","); supplier(l,r,f,t,"initializer_");
#else
            P(",\"initializer_paid_event\":"); paid(l,r,f,t->site,t->ordinal,t->visit);
#endif
            P(",\"let_site\":{"); loc(l,binder); P("}");
        }
        else {
            P("\"binder\":"); S(f->caller?r->im->nodes[f->call].formals[p->binding]:r->im->binder);
            if (!e->i) { P(",\"handle\":"); S(o->offered); }
            else { P(",\"bound_by_commit\":"); N(f->bound); }
        }
#ifdef LOOM_A3
        if (!arm)
#endif
        { P(",\"reference\":"); ref(l,e->box); }
    }
    P("},\"start\":"); S(o->start); P(",\"start_context\":"); context(l,r); P(",\"terminal\":{");
    END(3)
    if (ok) { P("\"commit\":"); paid(l,r,f,e->i,r->prefix+1,r->im->visits[e->i]); }
    if (e->state==HOST || e->state==AFTER) {
        if (ok) P(",");
        MARK(from);
        P("\"stop\":{\"after\":"); S(ok?"commit":e->before?"before-quote":"hold");
        P(",\"cause\":"); S(e->cause); P(",\"committed_pair\":"); amount(l,settled,false);
        P(",\"committed_prefix\":"); N(r->prefix+ok);
        P(",\"definition\":"); S(p->definition); P(",\"occurrence\":"); S(p->occ);
        P(",\"outstanding_at_stop\":"); amount(l,ok || e->before?(pair_t){0}:e->request,false);
        P(",\"phase\":\"HostStop\"");
        if (!e->before) { P(",\"scheduled_stage\":"); S(ok?"after_commit":"after_full_hold"); }
        P(",\"site\":"); S(p->site); P(",\"visit\":"); N(r->im->visits[e->i]); P("}");
        MARK(to);
    } else if (!ok) {
        MARK(from);
        P("\"stop\":{\"axis\":"); S(axis(r,e->state)); P(",\"definition\":"); S(p->definition);
        P(",\"limiting_scope\":"); S(o->scope); P(",\"occurrence\":"); S(p->occ);
        P(",\"phase\":"); S(phase); P(",\"site\":"); S(p->site); P(",\"visit\":"); N(r->im->visits[e->i]); P("}");
        MARK(to);
    }
    P("},\"trail_prefix\":[],\"visit\":"); N(r->im->visits[e->i]); P("}\n");
}
/* Synchronous, unbuffered writes. Never retry or roll back a published debit. */
bool a1_transport(run *r,line *l) {
    if (l->failed || r->transport_stop) return false;
    HANDLE sink=(HANDLE)_get_osfhandle(_fileno(r->sink));
    size_t off=0;
    while (off<l->length) {
        DWORD sent=0,amount=(DWORD)((l->length-off)>1048576?1048576:l->length-off);
#ifdef A1_SEND_RECORD
        if (l==&r->pending && r->published==A1_SEND_RECORD && !off) {
            r->transport_stop=true;
            /* The planted exit witnesses the one failed attempt. No U7 stderr on transport failure. */
            if (sent==0 && r->prefix==A1_SEND_RECORD && r->activation==(uint64_t)A1_SEND_FRAME+(r->im->nodes[r->current].op==CALL) &&
                !strcmp(r->im->nodes[r->current].site,A1_SEND_SITE) && r->im->visits[r->current]==A1_SEND_VISIT)
                ++r->observation;
            return false;
        }
#endif
        BOOL ok=WriteFile(sink,l->data+off,amount,&sent,NULL);
        live_stdout(sent);
        r->accepted+=sent;
        if (!ok || !sent || sent!=amount) { r->transport_stop=true; return false; }
        off+=sent;
    }
    return true;
}
static bool finish_line(run *r,line *l,const char *reason) {
    P("\n");
#ifdef LOOM_A2
    if (l->over) reason=l->at_limit;
#endif
    if (!l->failed) ++r->published;
    bool ok=a1_transport(r,l);
    free(l->data); *l=(line){0};
    if (!ok && !r->fault && !r->transport_stop) r->resource=reason;
    return ok;
}
#ifdef LOOM_A3
#define A1_LET_PRINTER
#include "a1_case.h"
#define A1_ANALYSIS_PRINTER
#include "a1_analysis.h"
#define A1_RULE_PRINTER
#include "a1_rules.h"
/* The one ground that a walk of the roots found, with the labels on the path to it. */
static void root_report(line *l,run *r) {
    const m1_offer *o=r->o;
    const m1_natural_entry *root=o->pool+r->found.path[0],*bad=o->pool+r->found.path[r->found.depth-1];
    const node *site=r->im->nodes+r->found.site;
    P("{\"alternative\":"); P(bad->number); P(",\"catalogue_reference\":"); S(bad->key);
    P(",\"category\":\"admission\",\"cause\":"); S(r->found.cause); P(",\"choice\":"); S(bad->choice);
    P(",\"count\":"); P(bad->count); P(",\"detail\":"); S(r->found.cause); P(",\"locus\":{");
    if (r->found.kind==LITERAL_ROOT) { P("\"definition\":"); S(site->definition); P(",\"kind\":\"literal\",\"occurrence\":"); S(site->occ); }
    else if (r->found.kind==INPUT_ROOT) { P("\"handle\":"); S(o->offered); P(",\"kind\":\"input\""); }
    else P("\"kind\":\"builtin\"");
    P(",\"reference\":"); S(root->key);
    if (r->found.kind==LITERAL_ROOT) { P(",\"site\":"); S(site->site); }
    P("},\"path\":[");
    for (size_t i=0;i<r->found.depth;++i) { if (i) P(","); S(o->pool[r->found.path[i]].key); }
    P("],\"phase\":\"pre-entry\",\"subject\":{\"kind\":\"program\",\"program\":"); S(o->program); P("}}");
}
#endif
bool a1_report(run *r,const char *cause) {
    A1_NO_LINE(true);
    line out={0},*l=&out;
    const m1_offer *o=r->o;
#ifdef LOOM_A2
    /* A report is the only line of its run, so it may have all the bytes that the launcher takes, two records' worth. One of E3
       can need more: it has a label up to three times, so it can be longer than its offer. */
    l->limit=2*(size_t)A1_RECORD_BYTES; l->at_limit="record bytes";
#endif
    A1_WATCH(l,r,10);
#ifdef LOOM_A3
    if (r->im->choice_faults || r->root_faults) {
        P("{\"batch\":"); S(o->batch); P(",\"kind\":\"pre-entry\",\"observer\":"); S(o->observer); P(",\"report\":");
        if (r->root_faults) root_report(l,r);
        else { P(r->im->report[0]); S(o->program); P(r->im->report[1]); }
        P(",\"start\":"); S(o->start); P("}"); return finish_line(r,l,"record storage");
    }
#endif
    bool missing=r->missing!=0,handle=!r->input;
#ifdef LOOM_A2
    handle=r->unmapped; /* the pool is made only after the grounds */
#endif
    bool structural=!strcmp(cause,"structural-selection");
    bool unknown=!strcmp(cause,"unknown-occurrence"),zero=!strcmp(cause,"visit-zero");
    bool selection=structural || unknown || zero;
    P("{\"batch\":"); S(o->batch); P(",\"kind\":\"pre-entry\",\"observer\":"); S(o->observer);
    reading(l,o); P(",\"report\":{\"category\":"); S(missing?"profile":(handle || structural)?"admission":"configuration");
    if (LOCATED(o)) { P(",\"cause\":"); S(cause); }
    P(",\"detail\":");
    S(!LOCATED(o) && zero?"selection-visit-out-of-range":
      !LOCATED(o) && unknown?"unknown-selected-occurrence":cause);
    if (LOCATED(o)) {
        P(",\"locus\":{");
        if (selection) {
            P("\"kind\":\"selection\",\"selection\":["); S(o->select_definition);
            P(","); S(o->select_occurrence); P(","); P(o->select_visit); P("]");
        } else if (handle) {
            P("\"admission_map\":"); S(o->admission_map); P(",\"kind\":\"handle\",\"offered\":["); S(o->offered); P("]");
        } else {
            P("\"export\":"); S(o->export_name); P(",\"kind\":"); S(missing || !strcmp(cause,"unresolvable-profile")?"profile":"export");
            if (missing || !strcmp(cause,"unresolvable-profile")) { P(",\"profile\":"); S(o->profile); }
        }
        P("}");
        if (missing) {
            P(",\"operations\":[{\"occurrence\":{"); loc(l,r->im->nodes+r->missing); P("},\"operation\":"); S(op(r->im->nodes[r->missing].op)); P("}]");
        }
        P(",\"phase\":\"pre-entry\",\"subject\":{\"kind\":\"program\",\"program\":"); S(o->program); P("}");
    }
    else if (selection) {
        P(",\"selection\":["); S(o->select_definition); P(","); S(o->select_occurrence);
        P(","); P(o->select_visit); P("]");
    } else if (missing) {
        const node *site=r->im->nodes+r->missing;
        P(",\"operations\":[{\"occurrence\":{"); loc(l,site);
        P("},\"operation\":"); S(op(site->op)); P("}],\"profile\":"); S(o->profile);
        P(",\"program\":"); S(o->program);
    } else if (!strcmp(cause,"unknown-profile")) {
        P(",\"profile\":"); S(o->profile);
    }
    P("},\"start\":"); S(o->start); P("}"); return finish_line(r,l,"record storage");
}
static void access_value(line *l,run *r,block *b) {
    P("{\"access\":\"natural-payload\",\"observer\":"); S(r->o->observer);
    P(",\"phase\":\"Projection\",\"reference\":"); ref(l,b); P("}");
}
static void cause_field(line *l,run *r) {
    if (r->stop==HOST || r->stop==AFTER) { P("\"cause\":"); S(r->cause); }
    else { P("\"axis\":"); S(axis(r,r->stop)); }
}
#ifdef LOOM_A2
/* The printer's three limits. Each is the last value that passes. A stop at one is a limit of this tool: exit 3, a text of
   its own, no projection record, and nothing said about the program's result.
   PROVISIONAL, as the bytes of any record are. */
#ifndef A1_PROJECTION_BYTES
#define A1_PROJECTION_BYTES A1_RECORD_BYTES
#endif
#define A1_ACCESS_BYTES 87 /* of the shortest access with its comma: a natural, an ordinary observer, an empty name */
/* The default for the accesses and for the tuples that are open at once. It follows from the bytes, here and nowhere else: the
   next power of two above the accesses that fit. So the bytes always stop a record first, and these two only bound the walk. */
static size_t walk_limit(void) {
    size_t most=1;
    while (most<=(size_t)A1_PROJECTION_BYTES/A1_ACCESS_BYTES) most*=2;
    return most;
}
#ifndef A1_PROJECTION_ACCESSES
#define A1_PROJECTION_ACCESSES walk_limit()
#endif
#ifndef A1_PROJECTION_DEPTH
#define A1_PROJECTION_DEPTH walk_limit()
#endif
static void stop_at(line *l,const char *limit) { l->at_limit=limit; l->over=l->failed=true; }
typedef struct { const block *tuple; size_t next; } cursor; /* an open tuple or case, and the slot to read next */
/* One access of a tuple or a case: its header, or one slot, counted from 1. */
static void access_tuple(line *l,run *r,const block *t,size_t position) {
    P("{\"access\":"); S(position?"construction-slot":"construction-header"); P(",\"observer\":"); S(r->o->observer);
    if (position) { P(",\"obtained_reference\":"); ref(l,t->slot[position-1]); }
    P(",\"phase\":\"Projection\"");
    if (position) { P(",\"position\":"); N(position); }
    P(",\"reference\":"); ref(l,t); P("}");
}
/* Print the value from its root: each header, each slot in order, and after a slot all of its child. A child that two slots
   share is printed at each. The accesses go to l and the value's text to `text`. The path lies in `open`, one cursor for each
   open tuple, so nothing recurses. */
static void walk_value(line *l,line *text,run *r,block *v) {
    cursor *open=NULL;
    size_t depth=0,capacity=0,accesses=0,deepest=A1_PROJECTION_DEPTH,most=A1_PROJECTION_ACCESSES;
    while (!l->failed && !text->failed && (v || depth)) {
#ifndef LOOM_A3
        if (v && v->kind==A1_CASE && v->tag.choice>=BUILT_IN_CHOICES) { refuse(l,r,"a case of another choice is not in this image"); break; }
#endif
        if (v && v->kind!=A1_NATURAL && depth==deepest) { stop_at(l,"projection depth"); break; }
        cursor *c=v?NULL:open+depth-1;
        if (c && c->next==c->tuple->arity) { put(text,c->tuple->kind==A1_CASE?")":"\xe2\x9f\xa9"); --depth; continue; }
        if (c && !a1_live_slot(r,c->tuple,c->next,"project")) { l->failed=true; break; }
        if (accesses==most) { stop_at(l,"projection accesses"); break; }
        if (accesses++) P(",");
        if (c) {
            if (c->next) put(text,",");
            v=c->tuple->slot[c->next++];
            access_tuple(l,r,c->tuple,c->next);
            continue;
        }
        if (v->kind==A1_NATURAL) { access_value(l,r,v); natural(text,&v->n); v=NULL; continue; }
        if (depth==capacity) {
            size_t more=capacity?2*capacity:16;
            cursor *p=realloc(open,more*sizeof *open);
            if (!p) { l->failed=true; break; }
            open=p; capacity=more;
        }
        access_tuple(l,r,v,0);
#ifdef LOOM_A3
        if (v->kind==A1_CASE) { put(text,r->im->choices[v->tag.choice].name); put(text,"."); integer(text,v->tag.number); put(text,"("); }
#else
        if (v->kind==A1_CASE) { put(text,built_in_choices[v->tag.choice].name); put(text,"."); integer(text,v->tag.number); put(text,"("); }
#endif
        else put(text,"\xe2\x9f\xa8");
        open[depth++]=(cursor){v,0};
        v=NULL;
    }
    free(open);
    if (text->failed && !l->failed) { l->failed=true; l->over=text->over; }
}
#endif
bool a1_project(run *r) {
    line out={0},*l=&out; const m1_offer *o=r->o;
    block *b=r->stop==PAID?r->result->box:NULL;
    if (!b && r->stop==PAID) { r->fault="missing projection owner"; return false; }
    if (b && !a1_live(r,b,"projection","project")) return false;
#ifdef LOOM_A2
    line text={.limit=A1_PROJECTION_BYTES};
    l->limit=text.limit; l->at_limit="projection bytes";
#endif
    A1_WATCH(l,r,4);
    bool linked=!strcmp(o->observer,"linked-exact");
    P("{\"batch\":"); S(o->batch); P(",\"kind\":\"public-projection\",\"observer\":"); S(o->observer);
    P(",\"private_projection_accesses\":[");
#ifdef LOOM_A2
    if (b) walk_value(l,&text,r,b);
#ifdef LOOM_NOTE
    /* The same walk with the same limits, but only the answer is kept, in the spelling of the record. */
    if (b && b->kind!=A1_NATURAL) { P("\""); append(&r->answer,"\"",1); }
    append(&r->answer,text.data,text.length);
    if (b && b->kind!=A1_NATURAL) append(&r->answer,"\"",1);
    if (l->failed || r->answer.failed) r->resource=l->over?l->at_limit:"answer storage";
    free(text.data); free(l->data);
    return !r->resource;
#endif
#else
    if (b) access_value(l,r,b);
#endif
    P("],\"projection\":{");
    if (linked) { P("\"available\":"); available(l,r,r->sampled?r->sample_spent:r->spent); P(","); }
    P("\"later_readable_state\":{},\"public_actions\":[]");
#ifdef LOOM_A2
    if (b) {
        /* A natural is a number, any other value one string. */
        const char *quote=b->kind==A1_NATURAL?"":"\"";
        P(",\"result\":"); P(quote); append(l,text.data,text.length); P(quote);
    }
    free(text.data);
#else
    if (b) { P(",\"result\":"); natural(l,&b->n); }
#endif
    if (linked) { P(",\"selected_debit\":"); amount(l,r->sample_cost,false); }
    if (!b) { P(",\"stop\":{"); cause_field(l,r); P("}"); }
    P("}"); reading(l,o); P(",\"start\":"); S(o->start); P("}");
    if (!finish_line(r,l,"record storage")) return false;
#ifdef A1_PLANT_A8
    A1_OBS(r,"reader",o->reading!=NULL);
    return true;
#endif
    if (!o->reading) return true;
    A1_WATCH(l,r,5);
    P("{\"answer\":{");
    if (!b) { cause_field(l,r); P(",\"kind\":\"unknown\""); }
    else {
        char *v=NULL;
        if (m1_nat_decimal(&b->n,&v)!=NAT_OK) { free(l->data); r->resource="reader storage"; return false; }
        if (o->accept && !strcmp(v,o->accept)) P("\"kind\":\"accept\"");
        else if (o->reject && !strcmp(v,o->reject)) P("\"kind\":\"reject\"");
        else { P("\"kind\":\"value\",\"value\":"); P(v); }
        free(v);
    }
    P("},\"batch\":"); S(o->batch);
    if (b) {
        P(",\"claim\":{\"build\":"); S(o->build); P(",\"definition\":"); S(r->im->definition);
        P(",\"input\":"); natural(l,&r->input->n); P(",\"result\":"); natural(l,&b->n); P("}");
    }
    P(",\"kind\":\"check-reader\",\"observer\":"); S(o->observer);
    if (b) { P(",\"private_claim_accesses\":["); access_value(l,r,r->input); P("]"); }
    reading(l,o); P(",\"start\":"); S(o->start);
    if (b) {
        P(",\"statement_premise\":");
        if (!o->statement) P("null");
        else { P("{\"accept\":"); P(o->accept); P(",\"reject\":"); P(o->reject); P(",\"statement\":"); S(o->statement); P("}"); }
    }
    P("}"); return finish_line(r,l,"reader storage");
}
