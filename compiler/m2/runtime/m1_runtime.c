#include "live.h"
#include "m1_internal.h"

#include <stdlib.h>

static const struct { unsigned work, construction; } price[] = {
    [M1_ENTRY] = {1,0}, [M1_LOCAL] = {1,0}, [M1_LITERAL] = {1,0}, [M1_CALL] = {1,0}
};

static m1_status invalid(m1_run *r, const char *why) { return m1_fail(r, M1_INVALID, why); }

static m1_ticket *owner(m1_run *r, const m1_value *v) {
    if (!v || v->run != r || !v->ordinal || v->ordinal > r->prefix) return NULL;
    m1_ticket *t = &r->ledger[v->ordinal];
    return t->owner == v && t->box ? t : NULL;
}

static void drop_box(m1_run *r, m1_box *b, size_t ordinal, const char *action) {
    (void)r; (void)ordinal; (void)action;
    --b->refs;
    M1_LOG(r, action, ordinal, b->key, b->refs);
    if (!b->refs) { m1_nat_clear(&b->payload); free(b); live_freed(); }
}

/* The row depends only on the operation. The work check reads the current grant balance. */
static m1_status quote(m1_run *r, m1_event *e, m1_op op) {
    if (r->visits[e->origin] == SIZE_MAX) return m1_fail(r, M1_INCOMPLETE, "visit counter limit");
    e->visit = ++r->visits[e->origin];
    e->prefix = r->prefix;
    e->requested_w = price[op].work; e->requested_c = price[op].construction;
    if (e->requested_w != 1 || e->requested_c != 0)
        return invalid(r, "unsupported price edition");
    if (m1_nat_zero(&r->w)) {
        if (m1_emit_event(r, e) == M1_OK) r->status = M1_WORK_CUT;
        return r->status;
    }
    if (r->prefix >= r->image->origin_count) return invalid(r, "acyclic paid-prefix bound");
    if (m1_nat_predecessor(&e->available_after, &r->w) != NAT_OK)
        return m1_fail(r, M1_INCOMPLETE, "hold storage unavailable");
    e->paid = true; r->hold = true;
    M1_LOG(r, "hold", e->prefix + 1, NULL, 0);
    return M1_OK;
}

static void cancel(m1_run *r, m1_event *e) {
    m1_nat_clear(&e->available_after);
    r->hold = false;
    M1_LOG(r, "cancel-hold", e->prefix + 1, NULL, 0);
}

/* Prepare the sampled balance before emitting. After a successful write the state
   changes below allocate nothing. A sink or storage failure ends the run. */
static m1_status commit(m1_run *r, m1_event *e) {
    bool sample = e->origin == r->selection && m1_nat_matches(&r->selected_visit, e->visit);
    m1_nat saved = {0};
    if (sample && m1_nat_copy(&saved, &e->available_after) != NAT_OK)
        return m1_fail(r, M1_INCOMPLETE, "sample storage unavailable");
    if (m1_emit_event(r, e) != M1_OK) { m1_nat_clear(&saved); return r->status; }
    if (sample) { m1_nat_clear(&r->selected_w); r->selected_w = saved; r->sampled = true; }
    m1_nat_clear(&r->w); r->w = e->available_after; e->available_after = (m1_nat){0};
    r->hold = false; ++r->prefix;
    r->ledger[r->prefix] = (m1_ticket){.origin=e->origin, .ordinal=r->prefix,
        .activation=e->incoming ? e->incoming : 1, .visit=e->visit};
    M1_LOG(r, "commit", r->prefix, NULL, 0);
    return M1_OK;
}

static bool at_site(m1_run *r, const m1_frame *f, size_t id, m1_op op) {
    if (r->status != M1_OK) return false;
    if (!r->admitted || id >= r->image->origin_count || r->image->origins[id].op != op ||
        r->active != f || (f && (f->returned || f->result_owner || f->def != r->image->origins[id].definition))) {
        invalid(r, "origin or activation mismatch");
        return false;
    }
    return true;
}

m1_status m1_enter(m1_run *r, size_t id, m1_frame **root) {
    if (!at_site(r, NULL, id, M1_ENTRY)) return r->status;
    if (!root || *root || r->prefix || id != r->image->entry_origin)
        return invalid(r, "invalid entry");
    m1_event e = {.origin = id, .box = r->offered_box};
    if (quote(r, &e, M1_ENTRY) != M1_OK) return r->status;
    m1_frame staged = {.def = r->image->origins[id].definition, .activation = 1,
                       .bound = 1, .arity = 1, .slots = {r->offered_box, NULL}};
    e.staged = &staged;
    if (commit(r, &e) != M1_OK) { cancel(r, &e); return r->status; }
    r->root = staged; r->activations = 1; *root = r->active = &r->root;
    return M1_OK;
}

m1_status m1_arguments(m1_run *r, m1_frame *f, size_t id) {
    if (!at_site(r, f, id, M1_CALL)) return r->status;
    if (!f || r->args.open) return invalid(r, "unfinished argument list");
    r->args = (m1_arguments_state){.open = true, .origin = id};
    return M1_OK;
}

static m1_status read_box(m1_run *r, m1_frame *f, size_t id, m1_box *box, m1_value *out) {
    if (!out || out->run || out->ordinal || !box) return invalid(r, "read destination or binding");
    if (!r->args.open && id != r->body_origin[f->def])
        return invalid(r, "non-body read outside argument list");
    size_t pos = 0;
    if (r->args.open) {
        const m1_origin *call = &r->image->origins[r->args.origin];
        if (r->args.count >= 2 || call->child[r->args.count] != id)
            return invalid(r, "read outside ordered argument position");
        for (size_t i = 0; i < r->args.count; ++i)
            if (!r->ledger[r->args.tickets[i]].owner) return invalid(r, "completed argument owner missing");
        pos = r->args.count + 1;
    }
    m1_event e = {.origin = id, .incoming = f->activation, .binder_commit = f->bound, .box = box};
    if (quote(r, &e, r->image->origins[id].op) != M1_OK) return r->status;
    if (box->refs == SIZE_MAX) {
        cancel(r, &e);
        return m1_fail(r, M1_INCOMPLETE, "box reference count limit");
    }
    ++box->refs; live_acquire();
    M1_LOG(r, "read-acquire", e.prefix + 1, box->key, box->refs);
    if (commit(r, &e) != M1_OK) {
        live_release();
        drop_box(r, box, e.prefix + 1, "read-rollback"); cancel(r, &e); return r->status;
    }
    r->ledger[r->prefix] = (m1_ticket){.origin=id, .ordinal=r->prefix, .activation=f->activation,
        .visit=e.visit, .position=pos, .holder_activation=f->activation, .witness=r->prefix, .box=box, .owner=out};
    *out = (m1_value){r, r->prefix};
    if (pos) r->args.tickets[r->args.count++] = r->prefix;
    else f->result_owner = r->prefix;
    return M1_OK;
}

m1_status m1_local(m1_run *r, m1_frame *f, size_t id, size_t slot, m1_value *out) {
    if (!at_site(r, f, id, M1_LOCAL)) return r->status;
    if (!f || slot >= f->arity || slot != r->image->origins[id].operand)
        return invalid(r, "local slot mismatch");
    return read_box(r, f, id, f->slots[slot], out);
}

m1_status m1_literal(m1_run *r, m1_frame *f, size_t id, size_t constant, m1_value *out) {
    if (!at_site(r, f, id, M1_LITERAL)) return r->status;
    if (!f || constant >= r->image->constant_count || constant != r->image->origins[id].operand)
        return invalid(r, "literal index mismatch");
    return read_box(r, f, id, r->constants[constant], out);
}

m1_status m1_call(m1_run *r, m1_frame *caller, size_t id,
                  m1_value *first, m1_value *second, m1_frame **callee) {
    if (!at_site(r, caller, id, M1_CALL)) return r->status;
    if (!caller || !callee || *callee || !r->args.open || r->args.origin != id || r->args.count != 2)
        return invalid(r, "incomplete call arguments");
    const m1_origin *site = &r->image->origins[id];
    m1_ticket *args[2] = {owner(r, first), owner(r, second)};
    for (size_t i = 0; i < 2; ++i) {
        m1_ticket *t = args[i];
        if (!t || t->assigned || t->witness != t->ordinal || t->ordinal != r->args.tickets[i] || t->origin != site->child[i] ||
            t->position != i + 1 || t->activation != caller->activation ||
            t->holder_activation != caller->activation)
            return invalid(r, "call requires the distinct paid ticket for each position");
    }
    if (args[0] == args[1]) return invalid(r, "duplicate paid ticket");
    args[0]->assigned = args[1]->assigned = true;
    m1_event e = {.origin = id, .incoming = caller->activation};
    if (quote(r, &e, M1_CALL) != M1_OK) return r->status;
    if (M1_FAULT_FRAME(r, e)) {
#ifdef M1_DEVELOPMENT
        if (!m1_audit_state(r, "at-frame-fault")) {
            cancel(r, &e); return m1_fail(r, M1_INCOMPLETE, "development account storage");
        }
#endif
        M1_LOG(r, "injected-frame-failure", e.prefix + 1, NULL, 0);
        cancel(r, &e);
        return m1_fail(r, M1_INJECTED, "injected callee-frame allocation failure at Stage");
    }
    m1_frame *next = calloc(1, sizeof *next);
    if (!next) { cancel(r, &e); return m1_fail(r, M1_INCOMPLETE, "callee frame allocation"); }
    *next = (m1_frame){.def=site->operand, .activation=r->activations + 1, .bound=e.prefix + 1,
        .arity=2, .slots={args[0]->box,args[1]->box}, .borrowed={args[0]->ordinal,args[1]->ordinal},
        .parent=caller};
    e.staged = next;
    if (commit(r, &e) != M1_OK) { free(next); cancel(r, &e); return r->status; }
    r->args = (m1_arguments_state){0};
    ++r->activations; *callee = r->active = next;
    M1_LOG(r, "frame-publish", r->prefix, NULL, next->activation);
    return M1_OK;
}

/* The frame records the token at body production. A returned callee token
   keeps its paid-read ordinal while its witness becomes the caller's call. */
static bool body_result(const m1_run *r, const m1_frame *f, const m1_ticket *t) {
    if (!t || t->ordinal != f->result_owner || !t->witness || t->witness > r->prefix)
        return false;
    const m1_ticket *witness = &r->ledger[t->witness];
    return witness->activation == f->activation && witness->origin == r->body_origin[f->def];
}

m1_status m1_return_value(m1_run *r, m1_frame *f, m1_value *v, m1_value *out) {
    if (r->status != M1_OK) return r->status;
    m1_ticket *t = owner(r, v);
    if (!f || r->active != f || f->returned || !t || t->holder_activation != f->activation ||
        !out || out->run || out->ordinal || r->args.open)
        return invalid(r, "missing return owner or invalid destination");
    if (!body_result(r, f, t)) return invalid(r, "return requires the paid body result owner");
    *out = *v; *v = (m1_value){0}; t->owner = out;
    t->holder_activation = f->parent ? f->parent->activation : 0;
    if (f->parent) {
        /* A call witnesses what it returns at its own commit. Its result owner
           is still the one acquired by the callee's paid read. */
        f->parent->result_owner = f->result_owner;
        t->witness = f->bound;
        r->ledger[f->bound].box = t->box;
    }
    f->returned = true;
    M1_LOG(r, f->parent ? "return-to-caller" : "return-to-projection", t->ordinal, t->box->key, t->box->refs);
    return M1_OK;
}

m1_status m1_leave(m1_run *r, m1_frame **p) {
    if (!p || !*p) return r->status;
    m1_frame *f = *p;
    if (f != r->active) return invalid(r, "unwind order");
    if (r->status == M1_OK && !f->returned) invalid(r, "frame left without return");
    r->active = f->parent;
    if (f != &r->root) free(f);
    *p = NULL;
    return r->status;
}

m1_status m1_release(m1_run *r, m1_value *v) {
    if (!v || (!v->run && !v->ordinal)) return r->status;
    m1_ticket *t = owner(r, v);
    if (!t) return invalid(r, "release requires the owning cell");
    for (m1_frame *f = r->active; f; f = f->parent)
        for (size_t i = 0; i < f->arity; ++i)
            if (f->borrowed[i] == t->ordinal) return invalid(r, "argument still borrowed by frame");
    live_release();
    drop_box(r, t->box, t->ordinal, "read-release");
    t->owner = NULL; *v = (m1_value){0};
    return r->status;
}

m1_status m1_project(m1_run *r, const m1_value *v) {
    if (r->status != M1_OK && r->status != M1_WORK_CUT) return r->status;
    if (r->active || r->cut_projected) return invalid(r, "projection order");
    const m1_box *box = NULL;
    if (r->status == M1_WORK_CUT) {
        if (v) return invalid(r, "work cut has no result");
    } else {
        m1_ticket *t = owner(r, v);
        if (!r->root.returned || !body_result(r, &r->root, t) || t->holder_activation != 0)
            return invalid(r, "missing transferred result owner at projection");
        box = t->box;
        if (box->kind != M1_NATURAL_BOX) return invalid(r, "projection requires a natural box");
        M1_LOG(r, "projection-witness", t->witness, box->key, box->refs);
        M1_LOG(r, "projection-read", t->ordinal, box->key, box->refs);
    }
    return m1_emit_projection(r, box);
}

void m1_close(m1_run *r) {
    if (!r) return;
    live_snapshot(r);
    while (r->active && r->active != &r->root) {
        m1_frame *f = r->active; r->active = f->parent; free(f);
    }
    for (size_t i = r->prefix; i > 0; --i) {
        m1_ticket *t = &r->ledger[i];
        if (t->owner) {
            live_backstop();
            drop_box(r, t->box, i, "close-unwind");
            t->owner = NULL;
        }
    }
    while (r->pooled) {
        live_pool_close();
        drop_box(r, r->pool[--r->pooled], 0, "pool-release");
    }
    free(r->pool); free(r->constants); free(r->visits); free(r->ledger); free(r->body_origin);
    m1_nat_clear(&r->initial_w); m1_nat_clear(&r->c); m1_nat_clear(&r->w);
    m1_nat_clear(&r->selected_w); m1_nat_clear(&r->selected_visit);
    free(r);
}
