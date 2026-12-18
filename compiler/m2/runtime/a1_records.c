#include "a1.h"
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <io.h>
#include <stdlib.h>
#include <string.h>
static void append(line *l, const char *s, size_t n) {
    if (l->failed || !n) return;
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

static void remaining(line *l,const char *s,size_t spent) {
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
    if (spent) l->failed=true;
    size_t j=0; while (j+1<length && t[j]=='0') ++j;
    put(l,t+j); free(t);
}
#define P(x) put(l,(x))
#define S(x) string(l,(x))
#define N(x) integer(l,(x))
static void available(line *l,run *r,pair_t d) {
    P("["); remaining(l,r->o->work,d.w); P(","); remaining(l,r->o->construction,d.c); P("]");
}
static void amount(line *l,pair_t q,bool unknown) {
    P("["); N(q.w); P(","); if (unknown) P("null"); else N(q.c); P("]");
}
static void ref(line *l,const block *b) {
    if (b->id.pool) S(b->id.pool);
    else { P("[\"formed\","); N(b->id.formed); P("]"); }
}
static const char *op(operation n) {
    static const char *const labels[]={"entry","local","literal","add","sub"};
    return labels[n];
}
static void loc(line *l,run *r,const node *p) {
    P("\"definition\":"); S(r->im->definition); P(",\"occurrence\":"); S(p->occ);
    P(",\"site\":"); S(p->site);
}
static void paid(line *l,run *r,size_t i,size_t ordinal) {
    P("{\"activation\":"); N(i?r->activation:r->activation+1); P(",\"commit_ordinal\":"); N(ordinal); P(","); loc(l,r,r->im->nodes+i);
    P(",\"visit\":"); N(r->im->visits[i]); P("}");
}
static void source_operand(line *l,run *r,size_t i,unsigned pos) {
    cell *c=r->frame+i;
    if (!c->box || c->index>=r->im->capacity) { l->failed=true; return; }
    P("{\"paid_event\":"); paid(l,r,i,r->im->tickets[c->index].ordinal);
    P(",\"position\":"); N(pos); P(",\"reference\":"); ref(l,c->box);
    P(",\"site\":{"); loc(l,r,r->im->nodes+i); P("}}");
}
static void pending(line *l,run *r,size_t i) {
    const node *child=r->im->nodes+i;
    P(",\"pending_primitives\":[");
    /* The parent chain is static. Visit outermost first without recursion. */
    while (child->parent) child=r->im->nodes+child->parent;
    while (child!=r->im->nodes+i) {
        const node *a=r->im->nodes+i;
        while (r->im->nodes+a->parent!=child) a=r->im->nodes+a->parent;
        P("{\"activation\":"); N(r->activation); P(",\"child\":"); S(a->occ); P(",\"completed\":[");
        if (a->position==2) source_operand(l,r,child->left,1);
        P("],\"definition\":"); S(r->im->definition); P(",\"event\":"); S(op(child->op));
        P(",\"occurrence\":"); S(child->occ); P(",\"position\":"); N(a->position);
        P(",\"site\":"); S(child->site); P("}");
        child=a; if (child!=r->im->nodes+i) P(",");
    }
    P("]");
}
void a1_bit(void *data,unsigned pos,size_t i,unsigned v) {
    event *e=data; line *l=&e->reads;
#ifdef A1_PLANT_A17_PAD
    if (pos==2 && i>=e->q.b) A1_OBS(e->trace,"extra-right",i==e->trace->observation && !v);
#endif
    if (l->length) P(",");
    P("{\"digit\":"); N(v); P(",\"index\":"); N(i); P(",\"position\":"); N(pos);
    P(",\"reference\":"); ref(l,pos==1?e->x:e->y); P("}");
}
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
    P(",\"symbolic_deficit\":{\"C\":"); remaining(l,r->o->construction,r->spent.c);
    P(",\"definition\":"); S(r->im->definition); P(",\"expression\":");
    S(p->op==ADD?"max(0,bits(left+right)-C)":"max(0,bits(max(left-right,0))-C)");
    P(",\"occurrence\":"); S(p->occ); P(",\"operands\":["); ref(l,e->x); P(","); ref(l,e->y);
    P("],\"price_row\":"); S(op(p->op)); P(",\"profile\":"); S(r->o->profile);
    P(",\"site\":"); S(p->site); P(",\"visit\":"); N(r->im->visits[e->i]); P("}}");
}
static void publication(line *l,run *r,event *e,bool stage) {
    P("{");
    if (!e->i) {
        P("\"activation\":"); N(r->activation+1); P(",\"bindings\":[{\"binder\":"); S(r->im->binder);
        P(",\"bound_by_commit\":1,\"reference\":"); ref(l,e->box);
        P("}],\"definition\":"); S(r->im->definition); if (stage) P(",\"phase\":\"Stage\"");
    } else {
        if (e->x) {
            P("\"accesses\":[{\"access\":\"natural-payload\",\"phase\":\"Stage\",\"position\":1,\"reference\":");
            ref(l,e->x); P("},{\"access\":\"natural-payload\",\"phase\":\"Stage\",\"position\":2,\"reference\":");
            ref(l,e->y); P("}],\"binary_digits\":\"");
            for (size_t i=e->box->width;i--;) P(((e->box->n.limbs[i/32]>>(i%32))&1u)?"1":"0");
            P("\",\"interned\":"); P(e->hit?"true":"false"); P(",\"natural\":"); natural(l,&e->box->n); P(",");
        }
        if (stage) P("\"phase\":\"Stage\",");
        P("\"reference\":"); ref(l,e->box);
        if (e->x) { P(",\"width\":"); N(e->box->width); }
    }
    P("}");
}
static void fragments(line *l,run *r,event *e,const node *p,pair_t after) {
    P("[{"); if (e->x) price(l,e,p->op==ADD);
    P("\"phase\":\"Quote\",\"requested\":"); amount(l,e->request,e->x!=NULL);
    P("},{\"affordable\":"); P(e->state==WORK?"false":"true"); P(",\"phase\":\"WorkCheck\"");
    if (e->state==WORK) {
        if (e->x) evidence(l,r,e,p);
        P("}]"); return;
    }
    P("},{\"pair\":");
    if (e->x) {
        pair(l,e->request.w,0); P(",\"phase\":\"WorkHold\",\"unreserved\":");
        available(l,r,(pair_t){r->spent.w+e->request.w,r->spent.c});
        P("},{\"construction\":"); N(e->request.c); P(",\"digit_reads\":[");
        append(l,e->reads.data,e->reads.length);
        P("],\"phase\":\"SizePass\"}");
        if (e->state==CONSTRUCTION) {
            P(",{\"affordable\":false,\"deficit\":"); N(e->deficit.c);
            P(",\"phase\":\"ConstructionCheck\"},{\"pair\":"); pair(l,e->request.w,0);
            P(",\"phase\":\"Release\"}]"); return;
        }
        P(",{\"pair\":"); amount(l,e->request,false); P(",\"phase\":\"FullHold\",\"replaces\":"); pair(l,e->request.w,0);
    } else P("[1,0],\"phase\":\"Hold\"");
    P(",\"unreserved\":"); available(l,r,after); P("},");
    if (e->state==HOST) {
        P("{\"after\":\"hold\",\"cause\":\"memory guard\",\"outstanding\":"); amount(l,e->request,false);
        P(",\"phase\":\"HostStop\"},{\"pair\":"); amount(l,e->request,false); P(",\"phase\":\"Release\"}]"); return;
    }
    publication(l,r,e,true); P(",{\"debit\":"); amount(l,e->request,false);
    P(",\"paid_event\":"); paid(l,r,e->i,r->prefix+1); P(",\"phase\":\"Commit\",\"publication\":");
    publication(l,r,e,false); P("}]");
}

static void reading(line *l,const m1_offer *o) {
    if (o->reading) { P(",\"reading\":"); S(o->reading); }
}
static void context(line *l,run *r) {
    const m1_offer *o=r->o;
    P("{\"admission\":"); S(o->admission); P(",\"admission_map\":"); S(o->admission_map);
    if (o->reading) { P(",\"admitted_input\":"); ref(l,r->input); }
    P(",\"build\":"); S(o->build); P(",\"descriptors\":{\"canonical\":"); S(o->canonical);
    P(",\"hash\":"); S(o->hash); P(",\"profile\":"); S(o->profile); P("}");
    if (o->reading) { P(",\"entry\":"); S(r->im->definition); }
    P(",\"export\":"); S(o->export_name);
    if (o->reading) { P(",\"grant\":{\"C\":"); P(o->construction); P(",\"W\":"); P(o->work); P("}"); }
    P(",\"offered\":["); S(o->offered); P("],\"program\":"); S(o->program); reading(l,o);
    P(",\"schedule\":"); S(o->schedule); P(",\"scope\":"); S(o->scope);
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
void a1_record(run *r,event *e,line *l) {
    const m1_offer *o=r->o;
    const node *p=r->im->nodes+e->i;
    bool ok=e->state==PAID || e->state==AFTER;
    pair_t debit=ok?e->request:(pair_t){0};
    pair_t settled={r->spent.w+debit.w,r->spent.c+debit.c};
    pair_t tentative={r->spent.w+e->request.w,r->spent.c+e->request.c};
    const char *phase=ok?"Commit":e->state==WORK?"WorkCheck":e->state==CONSTRUCTION?"ConstructionCheck":"HostStop";
    P("{\"activation\":"); if (e->i) N(r->activation); else P("null"); P(",\"attempted_debit\":");
    if (ok) amount(l,debit,false); else P("null");
    P(",\"balances_before\":"); available(l,r,r->spent); P(",\"batch\":"); S(o->batch);
    P(",\"committed_pair\":"); amount(l,settled,false);
    P(",\"committed_prefix_after\":"); N(r->prefix+ok); P(",\"committed_prefix_before\":"); N(r->prefix);
    P(",\"debit_attempted\":"); P(ok?"true":"false"); P(",\"deficits\":"); amount(l,e->deficit,e->unknown_d);
    P(",\"definition\":"); S(r->im->definition); P(",\"event\":"); S(op(p->op));
    P(",\"event_debit\":"); amount(l,debit,false); P(",\"fragments\":"); fragments(l,r,e,p,tentative);
    P(",\"held_account\":[],\"holds_consumed\":["); if (ok) amount(l,debit,false);
    P("],\"holds_reached\":[");
    if (e->state!=WORK) {
        if (e->x) { pair(l,e->request.w,0); if (e->state!=CONSTRUCTION) P(","); }
        if (e->state!=CONSTRUCTION) amount(l,e->request,false);
    }
    P("],\"holds_released\":[");
    if (e->state==HOST) amount(l,e->request,false);
    if (e->state==CONSTRUCTION) pair(l,e->request.w,0);
    P("],\"initial\":"); available(l,r,(pair_t){0}); P(",\"kind\":\"private-event\",\"latest_debit\":");
    amount(l,ok?debit:r->latest,false); P(",\"observer\":"); S(o->observer); P(",\"occurrence\":"); S(p->occ);
    P(",\"outstanding\":[0,0],\"pending_arguments\":[]");
    if (p->parent) pending(l,r,e->i);
    P(",\"phase\":"); S(phase);
    if (e->x) {
        P(",\"primitive\":{\"position_check\":\"unreached\",\"result_source\":");
        if (!ok) P("\"unreached\",\"route\":\"unreached\"}");
        else {
            P("{\"kind\":"); S(p->op==ADD?"constructed-sum":"constructed-difference");
            P(",\"reference\":"); ref(l,e->box); P("},\"route\":"); S(p->op==ADD?"natural-add":"natural-sub"); P("}");
        }
    }
    reading(l,o); P(",\"request_prefix\":[],\"requested\":"); amount(l,e->request,e->unknown_c);
    P(",\"settled\":"); available(l,r,settled); P(",\"site\":"); S(p->site); P(",\"source\":{");
    if (e->x) {
        P("\"operands\":["); source_operand(l,r,p->left,1); P(","); source_operand(l,r,p->right,2); P("]");
    } else {
        if (p->op==LITERAL) { P("\"literal\":"); S(p->literal); }
        else {
            P("\"binder\":"); S(r->im->binder);
            if (!e->i) { P(",\"handle\":"); S(o->offered); }
            else P(",\"bound_by_commit\":1");
        }
        P(",\"reference\":"); ref(l,e->box);
    }
    P("},\"start\":"); S(o->start); P(",\"start_context\":"); context(l,r); P(",\"terminal\":{");
    if (ok) { P("\"commit\":"); paid(l,r,e->i,r->prefix+1); }
    if (e->state==HOST || e->state==AFTER) {
        if (ok) P(",");
        P("\"stop\":{\"after\":"); S(ok?"commit":"hold");
        P(",\"cause\":\"memory guard\",\"committed_pair\":"); amount(l,settled,false);
        P(",\"committed_prefix\":"); N(r->prefix+ok);
        P(",\"definition\":"); S(r->im->definition); P(",\"occurrence\":"); S(p->occ);
        P(",\"outstanding_at_stop\":"); amount(l,ok?(pair_t){0}:e->request,false);
        P(",\"phase\":\"HostStop\",\"scheduled_stage\":"); S(ok?"after_commit":"after_full_hold");
        P(",\"site\":"); S(p->site); P(",\"visit\":"); N(r->im->visits[e->i]); P("}");
    } else if (!ok) {
        P("\"stop\":{\"axis\":"); S(axis(r,e->state)); P(",\"definition\":"); S(r->im->definition);
        P(",\"limiting_scope\":"); S(o->scope); P(",\"occurrence\":"); S(p->occ);
        P(",\"phase\":"); S(phase); P(",\"site\":"); S(p->site); P(",\"visit\":"); N(r->im->visits[e->i]); P("}");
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
#ifdef A1_PLANT_TP1
        if (l==&r->pending && r->published==4 && !off) {
            r->transport_stop=true;
            /* The planted exit witnesses the one failed attempt. No U7 stderr on TP1. */
            if (sent==0 && r->prefix==4 && r->activation==1 &&
                !strcmp(r->im->nodes[r->current].site,"d0.n0") && r->im->visits[r->current]==1)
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
    if (!l->failed) ++r->published;
    bool ok=a1_transport(r,l);
    free(l->data); *l=(line){0};
    if (!ok && !r->transport_stop) r->resource=reason;
    return ok;
}
bool a1_report(run *r,const char *cause) {
    line out={0},*l=&out;
    const m1_offer *o=r->o;
    A1_WATCH(l,r,10);
    bool missing=r->missing!=0,handle=!r->input;
    P("{\"batch\":"); S(o->batch); P(",\"kind\":\"pre-entry\",\"observer\":"); S(o->observer);
    reading(l,o); P(",\"report\":{\"category\":"); S(missing?"profile":handle?"admission":"configuration");
    if (o->reading) { P(",\"cause\":"); S(cause); }
    P(",\"detail\":"); S(cause);
    if (o->reading) {
        P(",\"locus\":{");
        if (!strcmp(cause,"visit-zero")) {
            P("\"kind\":\"selection\",\"selection\":["); S(o->select_definition);
            P(","); S(o->select_occurrence); P(",0]");
        } else if (handle) {
            P("\"admission_map\":"); S(o->admission_map); P(",\"kind\":\"handle\",\"offered\":["); S(o->offered); P("]");
        } else {
            P("\"export\":"); S(o->export_name); P(",\"kind\":"); S(missing || !strcmp(cause,"unresolvable-profile")?"profile":"export");
            if (missing || !strcmp(cause,"unresolvable-profile")) { P(",\"profile\":"); S(o->profile); }
        }
        P("}");
        if (missing) {
            P(",\"operations\":[{\"occurrence\":{"); loc(l,r,r->im->nodes+r->missing); P("},\"operation\":"); S(op(r->im->nodes[r->missing].op)); P("}]");
        }
        P(",\"phase\":\"pre-entry\",\"subject\":{\"kind\":\"program\",\"program\":"); S(o->program); P("}");
    }
    else if (missing) {
        const node *site=r->im->nodes+r->missing;
        P(",\"operations\":[{\"occurrence\":{"); loc(l,r,site);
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
    if (r->stop==HOST || r->stop==AFTER) P("\"cause\":\"memory guard\"");
    else { P("\"axis\":"); S(axis(r,r->stop)); }
}
bool a1_project(run *r) {
    line out={0},*l=&out; const m1_offer *o=r->o;
    block *b=r->stop==PAID?r->result->box:NULL;
    if (!b && r->stop==PAID) { r->fault="missing projection owner"; return false; }
    A1_WATCH(l,r,4);
    bool linked=!strcmp(o->observer,"linked-exact");
    P("{\"batch\":"); S(o->batch); P(",\"kind\":\"public-projection\",\"observer\":"); S(o->observer);
    P(",\"private_projection_accesses\":["); if (b) access_value(l,r,b);
    P("],\"projection\":{");
    if (linked) { P("\"available\":"); available(l,r,r->sampled?r->sample_spent:r->spent); P(","); }
    P("\"later_readable_state\":{},\"public_actions\":[]");
    if (b) { P(",\"result\":"); natural(l,&b->n); }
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
