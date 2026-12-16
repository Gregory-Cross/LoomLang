#include "live.h"
#include "m1_internal.h"

#include <stdlib.h>
#include <string.h>

typedef struct { char *data; size_t length, capacity; bool failed; } line;

static void append(line *l, const char *s, size_t n) {
    if (l->failed || !n) return;
    if (n > (size_t)PTRDIFF_MAX - l->length) { l->failed = true; return; }
    size_t need = l->length + n;
    if (need > l->capacity) {
        size_t cap = l->capacity ? l->capacity : 256;
        while (cap < need && cap <= (size_t)PTRDIFF_MAX / 2) cap *= 2;
        if (cap < need) cap = need;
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
static void balance(line *l, const m1_nat *w, const m1_nat *c) {
    put(l,"["); natural(l,w); put(l,","); natural(l,c); put(l,"]");
}
static void pair(line *l, size_t w, size_t c) {
    put(l,"["); integer(l,w); put(l,","); integer(l,c); put(l,"]");
}
static m1_status publish(m1_run *r, line *l) {
    put(l, "\n");
    if (!l->failed) live_stdout(l->length);
    bool ok = !l->failed && fwrite(l->data, 1, l->length, r->sink) == l->length &&
              fflush(r->sink) == 0;
    free(l->data);
    return ok ? M1_OK : m1_fail(r, M1_INCOMPLETE, "record storage or sink unavailable");
}

static void selection(line *l, const m1_run *r) {
    put(l,"["); string(l,r->offer->select_definition); put(l,",");
    string(l,r->offer->select_occurrence); put(l,","); natural(l,&r->selected_visit); put(l,"]");
}
static void start_context(line *l, const m1_run *r) {
    const m1_offer *o = r->offer;
    put(l,"{\"admission\":"); string(l,o->admission);
    put(l,",\"admission_map\":"); string(l,o->admission_map);
    put(l,",\"build\":"); string(l,o->build);
    put(l,",\"descriptors\":{\"canonical\":"); string(l,o->canonical);
    put(l,",\"hash\":"); string(l,o->hash); put(l,",\"profile\":"); string(l,o->profile);
    put(l,"},\"export\":"); string(l,o->export_name);
    put(l,",\"offered\":["); string(l,o->offered); put(l,"],\"program\":"); string(l,o->program);
    put(l,",\"schedule\":"); string(l,o->schedule); put(l,",\"scope\":"); string(l,o->scope);
    put(l,",\"selection\":"); selection(l,r); put(l,"}");
}
static void paid(line *l, const m1_run *r, size_t origin, size_t ordinal,
                 size_t activation, size_t visit) {
    const m1_origin *s = &r->image->origins[origin];
    put(l,"{\"activation\":"); integer(l,activation); put(l,",\"commit_ordinal\":"); integer(l,ordinal);
    put(l,",\"definition\":"); string(l,r->image->definitions[s->definition].name);
    put(l,",\"occurrence\":"); string(l,s->occurrence); put(l,",\"site\":"); string(l,s->label);
    put(l,",\"visit\":"); integer(l,visit); put(l,"}");
}
static void completed(line *l, const m1_run *r) {
    put(l,"[");
    for (size_t i = 0; i < r->args.count; ++i) {
        const m1_ticket *t = &r->ledger[r->args.tickets[i]];
        if (i) put(l,",");
        put(l,"{\"paid_event\":"); paid(l,r,t->origin,t->ordinal,t->activation,t->visit);
        put(l,",\"position\":"); integer(l,t->position); put(l,",\"reference\":"); string(l,t->box->key); put(l,"}");
    }
    put(l,"]");
}
static void pending(line *l, const m1_run *r, const m1_event *e) {
    const m1_origin *s = &r->image->origins[e->origin];
    if (!r->args.open || s->op == M1_CALL) { put(l,"[]"); return; }
    const m1_origin *call = &r->image->origins[r->args.origin];
    put(l,"[{\"activation\":"); integer(l,e->incoming); put(l,",\"child\":"); string(l,s->occurrence);
    put(l,",\"completed\":"); completed(l,r); put(l,",\"definition\":"); string(l,r->image->definitions[call->definition].name);
    put(l,",\"occurrence\":"); string(l,call->occurrence); put(l,",\"position\":"); integer(l,r->args.count + 1);
    put(l,",\"site\":"); string(l,call->label); put(l,",\"target\":"); string(l,r->image->definitions[call->operand].name);
    put(l,"}]");
}

static void source(line *l, const m1_run *r, const m1_event *e) {
    const m1_origin *s = &r->image->origins[e->origin];
    const m1_definition *d = &r->image->definitions[s->definition];
    if (s->op == M1_CALL) {
        const m1_definition *target = &r->image->definitions[s->operand];
        put(l,"{\"child_sites\":["); string(l,r->image->origins[s->child[0]].occurrence); put(l,",");
        string(l,r->image->origins[s->child[1]].occurrence); put(l,"],\"formals\":[");
        string(l,target->formal[0]); put(l,","); string(l,target->formal[1]); put(l,"],\"target\":");
        string(l,target->name); put(l,"}");
        return;
    }
    if (s->op == M1_LITERAL) { put(l,"{\"literal\":"); string(l,r->image->constants[s->operand].key); }
    else if (s->op == M1_LOCAL) {
        put(l,"{\"binder\":"); string(l,d->formal[s->operand]); put(l,",\"bound_by_commit\":"); integer(l,e->binder_commit);
    } else {
        put(l,"{\"binder\":"); string(l,d->formal[0]); put(l,",\"handle\":"); string(l,r->offer->offered);
    }
    put(l,",\"reference\":"); string(l,e->box->key); put(l,"}");
}

static void publication(line *l, const m1_run *r, const m1_event *e, bool stage) {
    if (e->staged) {
        const m1_frame *f = e->staged;
        const m1_definition *d = &r->image->definitions[f->def];
        put(l,"{\"activation\":"); integer(l,f->activation); put(l,",\"bindings\":[");
        for (size_t i = 0; i < f->arity; ++i) {
            if (i) put(l,",");
            put(l,"{\"binder\":"); string(l,d->formal[i]); put(l,",\"bound_by_commit\":"); integer(l,f->bound);
            put(l,",\"reference\":"); string(l,f->slots[i]->key); put(l,"}");
        }
        put(l,"],\"definition\":"); string(l,d->name);
        if (stage) put(l,",\"phase\":\"Stage\"");
    } else {
        put(l,"{");
        if (stage) put(l,"\"phase\":\"Stage\",");
        put(l,"\"reference\":"); string(l,e->box->key);
    }
    put(l,"}");
}

static void event_identity(line *l, const m1_run *r, const m1_event *e) {
    paid(l,r,e->origin,e->prefix + 1,e->incoming ? e->incoming : 1,e->visit);
}
static void requested(line *l, const m1_event *e) { pair(l,e->requested_w,e->requested_c); }
static void holds(line *l, const m1_event *e) {
    put(l,"["); if (e->paid) requested(l,e); put(l,"]");
}
static void fragments(line *l, const m1_run *r, const m1_event *e) {
    put(l,"[{\"phase\":\"Quote\"");
    if (r->image->origins[e->origin].op == M1_CALL) { put(l,",\"prepayment\":"); completed(l,r); }
    put(l,",\"requested\":"); requested(l,e);
    put(l,"},{\"affordable\":"); put(l,e->paid ? "true" : "false"); put(l,",\"phase\":\"WorkCheck\"}");
    if (e->paid) {
        put(l,",{\"pair\":"); requested(l,e); put(l,",\"phase\":\"Hold\",\"unreserved\":"); balance(l,&e->available_after,&r->c);
        put(l,"},"); publication(l,r,e,true);
        put(l,",{\"debit\":"); requested(l,e); put(l,",\"paid_event\":"); event_identity(l,r,e);
        put(l,",\"phase\":\"Commit\",\"publication\":"); publication(l,r,e,false); put(l,"}");
    }
    put(l,"]");
}

m1_status m1_emit_event(m1_run *r, const m1_event *e) {
    static const char *const kinds[] = {"entry","local","literal","call"};
    const m1_origin *s = &r->image->origins[e->origin];
    const char *definition = r->image->definitions[s->definition].name;
    size_t after = e->prefix + e->paid;
    line v = {0}; line *l = &v;
    put(l,"{\"activation\":"); if (e->incoming) integer(l,e->incoming); else put(l,"null");
    put(l,",\"attempted_debit\":"); if (e->paid) requested(l,e); else put(l,"null");
    put(l,",\"balances_before\":"); balance(l,&r->w,&r->c);
    put(l,",\"batch\":"); string(l,r->offer->batch); put(l,",\"committed_pair\":"); pair(l,after,0);
    put(l,",\"committed_prefix_after\":"); integer(l,after); put(l,",\"committed_prefix_before\":"); integer(l,e->prefix);
    put(l,",\"debit_attempted\":"); put(l,e->paid ? "true" : "false");
    put(l,",\"deficits\":"); pair(l,e->paid ? 0 : e->requested_w,0);
    put(l,",\"definition\":"); string(l,definition); put(l,",\"event\":"); string(l,kinds[s->op]);
    put(l,",\"event_debit\":"); pair(l,e->paid ? e->requested_w : 0,0);
    put(l,",\"fragments\":"); fragments(l,r,e);
    put(l,",\"held_account\":[],\"holds_consumed\":"); holds(l,e);
    put(l,",\"holds_reached\":"); holds(l,e); put(l,",\"holds_released\":[],\"initial\":"); balance(l,&r->initial_w,&r->c);
    put(l,",\"kind\":\"private-event\",\"latest_debit\":"); pair(l,after ? 1 : 0,0);
    put(l,",\"observer\":"); string(l,r->offer->observer); put(l,",\"occurrence\":"); string(l,s->occurrence);
    put(l,",\"outstanding\":[0,0],\"pending_arguments\":"); pending(l,r,e);
    put(l,",\"phase\":"); string(l,e->paid ? "Commit" : "WorkCheck");
    put(l,",\"request_prefix\":[],\"requested\":"); requested(l,e);
    put(l,",\"settled\":"); balance(l,e->paid ? &e->available_after : &r->w,&r->c);
    put(l,",\"site\":"); string(l,s->label); put(l,",\"source\":"); source(l,r,e);
    put(l,",\"start\":"); string(l,r->offer->start); put(l,",\"start_context\":"); start_context(l,r);
    put(l,",\"terminal\":");
    if (e->paid) { put(l,"{\"commit\":"); event_identity(l,r,e); put(l,"}"); }
    else {
        put(l,"{\"stop\":{\"axis\":\"work\",\"definition\":"); string(l,definition);
        put(l,",\"limiting_scope\":"); string(l,r->offer->scope); put(l,",\"occurrence\":"); string(l,s->occurrence);
        put(l,",\"phase\":\"WorkCheck\",\"site\":"); string(l,s->label); put(l,",\"visit\":"); integer(l,e->visit); put(l,"}}");
    }
    put(l,",\"trail_prefix\":[],\"visit\":"); integer(l,e->visit); put(l,"}");
    return publish(r,l);
}

m1_status m1_emit_report(m1_run *r, const char *category, const char *detail, bool selected) {
    line l = {0};
    put(&l,"{\"batch\":"); string(&l,r->offer->batch); put(&l,",\"kind\":\"pre-entry\",\"observer\":");
    string(&l,r->offer->observer); put(&l,",\"report\":{\"category\":"); string(&l,category);
    put(&l,",\"detail\":"); string(&l,detail);
    if (selected) { put(&l,",\"selection\":"); selection(&l,r); }
    put(&l,"},\"start\":"); string(&l,r->offer->start); put(&l,"}");
    if (publish(r,&l) == M1_OK) r->status = M1_REPORT;
    return r->status;
}

m1_status m1_emit_projection(m1_run *r, const m1_box *box) {
    bool linked = !strcmp(r->offer->observer,"linked-exact");
    line l = {0};
    put(&l,"{\"batch\":"); string(&l,r->offer->batch); put(&l,",\"kind\":\"public-projection\",\"observer\":");
    string(&l,r->offer->observer); put(&l,",\"private_projection_accesses\":[");
    if (box) {
        put(&l,"{\"access\":\"natural-payload\",\"observer\":"); string(&l,r->offer->observer);
        put(&l,",\"phase\":\"Projection\",\"reference\":"); string(&l,box->key); put(&l,"}");
    }
    put(&l,"],\"projection\":{");
    if (linked) { put(&l,"\"available\":"); balance(&l,r->sampled ? &r->selected_w : &r->w,&r->c); put(&l,","); }
    put(&l,"\"later_readable_state\":{},\"public_actions\":[]");
    if (box) { put(&l,",\"result\":"); natural(&l,&box->payload); }
    if (linked) { put(&l,",\"selected_debit\":"); pair(&l,r->sampled ? 1 : 0,0); }
    if (!box) put(&l,",\"stop\":{\"axis\":\"work\"}");
    put(&l,"},\"start\":"); string(&l,r->offer->start); put(&l,"}");
    if (publish(r,&l) == M1_OK) { r->cut_projected = true; r->status = M1_DONE; }
    return r->status;
}
