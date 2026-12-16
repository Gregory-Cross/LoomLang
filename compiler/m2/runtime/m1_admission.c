#include "live.h"
#include "m1_internal.h"

#include <stdlib.h>
#include <string.h>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

m1_status m1_fail(m1_run *r, m1_status code, const char *why) {
    if (r->status != M1_INCOMPLETE && r->status != M1_INJECTED && r->status != M1_INVALID) {
        r->status = code;
        r->diagnostic = why;
    }
    return r->status;
}

const char *m1_diagnostic(const m1_run *r) { return r ? r->diagnostic : "no run"; }

static m1_status number_error(m1_run *r, m1_num s) {
    return m1_fail(r, s == NAT_INVALID ? M1_INVALID : M1_INCOMPLETE,
                   s == NAT_INVALID ? "noncanonical exact natural" : "natural storage unavailable");
}

static bool image_shape(const m1_image *im) {
    if (!im || !im->subject_sha256 || strlen(im->subject_sha256) != 64 ||
        strspn(im->subject_sha256, "0123456789abcdef") != 64 || !im->profile ||
        !im->definitions || !im->definition_count || !im->origins ||
        im->entry_origin >= im->origin_count || (im->constant_count && !im->constants)) return false;
    for (size_t i = 0; i < im->definition_count; ++i) {
        const m1_definition *d = &im->definitions[i];
        if (!d->name || !d->arity || d->arity > 2) return false;
        for (size_t j = 0; j < d->arity; ++j) if (!d->formal[j]) return false;
    }
    for (size_t i = 0; i < im->origin_count; ++i) {
        const m1_origin *s = &im->origins[i];
        if (s->definition >= im->definition_count || !s->occurrence || !s->label) return false;
        switch (s->op) {
        case M1_ENTRY:
            if (i != im->entry_origin || im->definitions[s->definition].arity != 1) return false;
            break;
        case M1_LOCAL:
            if (s->operand >= im->definitions[s->definition].arity) return false;
            break;
        case M1_LITERAL:
            if (s->operand >= im->constant_count) return false;
            break;
        case M1_CALL:
            if (s->operand >= im->definition_count || im->definitions[s->operand].arity != 2 ||
                s->child[0] >= im->origin_count || s->child[1] >= im->origin_count ||
                s->child[0] == s->child[1]) return false;
            break;
        default: return false;
        }
    }
    return im->origins[im->entry_origin].op == M1_ENTRY;
}

/* In M1 a body is a single read or a call with two read children.
   Recover the result origin from the checked image, independently of the
   sequence of runtime calls made by the printer. Entry is never a body. */
static bool index_bodies(const m1_image *im, size_t *body) {
    for (size_t d = 0; d < im->definition_count; ++d) body[d] = im->entry_origin;
    for (size_t i = 0; i < im->origin_count; ++i) {
        const m1_origin *s = &im->origins[i];
        if (s->op != M1_ENTRY && (body[s->definition] == im->entry_origin || s->op == M1_CALL))
            body[s->definition] = i;
    }
    for (size_t d = 0; d < im->definition_count; ++d)
        if (body[d] == im->entry_origin) return false;
    for (size_t i = 0; i < im->origin_count; ++i) {
        const m1_origin *s = &im->origins[i];
        size_t result = body[s->definition];
        if (s->op == M1_CALL) {
            if (i != result) return false;
            for (size_t j = 0; j < 2; ++j) {
                const m1_origin *child = &im->origins[s->child[j]];
                if (child->definition != s->definition ||
                    (child->op != M1_LOCAL && child->op != M1_LITERAL)) return false;
            }
        } else if (i != im->entry_origin && i != result) {
            const m1_origin *call = &im->origins[result];
            if (call->op != M1_CALL || (call->child[0] != i && call->child[1] != i)) return false;
        }
    }
    return true;
}

m1_status m1_open(m1_run **out, const m1_image *im, const m1_offer *o, FILE *sink) {
    if (!out || *out || !o || !sink) return M1_INVALID;
    m1_run *r = calloc(1, sizeof *r);
    if (!r) return M1_INCOMPLETE;
    *out = r;
    r->image = im; r->offer = o; r->sink = sink; r->selection = SIZE_MAX;
    if (!image_shape(im)) return m1_fail(r, M1_INVALID, "unchecked image table");
    const char *fields[] = {o->subject_sha256, o->batch, o->start, o->observer, o->admission,
        o->admission_map, o->build, o->canonical, o->hash, o->profile, o->export_name,
        o->program, o->schedule, o->scope, o->offered, o->select_definition, o->select_occurrence,
        o->select_visit};
    for (size_t i = 0; i < sizeof fields / sizeof fields[0]; ++i)
        if (!fields[i]) return m1_fail(r, M1_INVALID, "missing envelope field");
    if (strcmp(o->subject_sha256, im->subject_sha256) || strcmp(o->profile, im->profile) ||
        (strcmp(o->profile, "b2-pair") && strcmp(o->profile, "b3-pair")) ||
        strcmp(o->export_name, "b") || strcmp(o->scope, "serial-root") ||
        strcmp(o->schedule, "no-external-interruption") ||
        strcmp(o->canonical, "K0") || strcmp(o->hash, "H0") ||
        (strcmp(o->observer, "ordinary") && strcmp(o->observer, "linked-exact")) ||
        (o->pool_count && !o->pool) || (o->admission_count && !o->admissions))
        return m1_fail(r, M1_INVALID, "incompatible image or envelope");
    if (im->definition_count > (size_t)PTRDIFF_MAX / sizeof *r->body_origin ||
        im->origin_count >= (size_t)PTRDIFF_MAX / sizeof *r->ledger ||
        o->pool_count > (size_t)PTRDIFF_MAX / sizeof *r->pool || im->constant_count > (size_t)PTRDIFF_MAX / sizeof *r->constants)
        return m1_fail(r, M1_INCOMPLETE, "runtime table size limit");
    r->ledger = calloc(im->origin_count + 1, sizeof *r->ledger);
    r->body_origin = calloc(im->definition_count, sizeof *r->body_origin);
    r->visits = calloc(im->origin_count, sizeof *r->visits);
    if (o->pool_count) r->pool = calloc(o->pool_count, sizeof *r->pool);
    if (im->constant_count) r->constants = calloc(im->constant_count, sizeof *r->constants);
    if (!r->body_origin || !r->ledger || !r->visits || (o->pool_count && !r->pool) ||
        (im->constant_count && !r->constants))
        return m1_fail(r, M1_INCOMPLETE, "runtime tables unavailable");
    if (!index_bodies(im, r->body_origin)) return m1_fail(r, M1_INVALID, "ambiguous M1 body origins");
#ifdef _WIN32
    if (_setmode(_fileno(sink), _O_BINARY) < 0)
        return m1_fail(r, M1_INCOMPLETE, "binary record sink unavailable");
#endif
    return M1_OK;
}

static m1_box *pool_key(const m1_run *r, const char *key) {
    for (size_t i = 0; i < r->pooled; ++i)
        if (!strcmp(r->pool[i]->key, key)) return r->pool[i];
    return NULL;
}

static m1_status pool_insert(m1_run *r, const m1_natural_entry *v) {
    if (!v->key || pool_key(r, v->key)) return m1_fail(r, M1_INVALID, "duplicate or absent pool key");
    m1_box *b = calloc(1, sizeof *b);
    if (!b) return m1_fail(r, M1_INCOMPLETE, "pool box allocation");
    live_allocated();
    m1_num s = m1_nat_parse(&b->payload, v->decimal);
    if (s == NAT_OK) s = m1_nat_width(&b->payload, &b->width);
    if (s != NAT_OK) { m1_nat_clear(&b->payload); free(b); live_freed(); return number_error(r, s); }
    for (size_t i = 0; i < r->pooled; ++i) {
        if (m1_nat_equal(&b->payload, &r->pool[i]->payload)) {
            m1_nat_clear(&b->payload); free(b); live_freed();
            return m1_fail(r, M1_INVALID, "duplicate catalogue value");
        }
    }
    b->key = v->key; b->kind = M1_NATURAL_BOX; b->refs = 1; r->pool[r->pooled++] = b; live_pool_acquire();
    M1_LOG(r, "pool-acquire", 0, b->key, b->refs);
    return M1_OK;
}

m1_status m1_admit(m1_run *r) {
    if (r->status != M1_OK) return r->status;
    if (r->admission_started) return m1_fail(r, M1_INVALID, "admission already started");
    r->admission_started = true;
    const m1_offer *o = r->offer;
    for (size_t i = 0; i < o->pool_count; ++i)
        if (pool_insert(r, &o->pool[i]) != M1_OK) return r->status;
    for (size_t i = 0; i < r->image->constant_count; ++i) {
        const m1_natural_entry *literal = &r->image->constants[i];
        if (!literal->key) return m1_fail(r, M1_INVALID, "absent constant key");
        m1_box *b = pool_key(r, literal->key);
        m1_nat expected = {0};
        m1_num s = m1_nat_parse(&expected, literal->decimal);
        if (s != NAT_OK) return number_error(r, s);
        bool match = b && m1_nat_equal(&b->payload, &expected);
        m1_nat_clear(&expected);
        if (!match) return m1_fail(r, M1_INVALID, "literal closure mismatch");
        r->constants[i] = b;
    }
    for (size_t i = 0; i < o->admission_count; ++i) {
        const m1_admission *a = &o->admissions[i];
        if (!a->handle || !a->reference) return m1_fail(r, M1_INVALID, "missing admission field");
        m1_box *b = pool_key(r, a->reference);
        if (!b) return m1_fail(r, M1_INVALID, "dangling admission target");
        for (size_t j = 0; j < i; ++j)
            if (!strcmp(o->admissions[j].handle, a->handle))
                return m1_fail(r, M1_INVALID, "duplicate admission handle");
        if (!strcmp(o->offered, a->handle)) r->offered_box = b;
    }
    m1_num s = m1_nat_parse(&r->selected_visit, o->select_visit);
    if (s == NAT_OK && o->work) s = m1_nat_parse(&r->initial_w, o->work);
    if (s == NAT_OK && o->construction) s = m1_nat_parse(&r->c, o->construction);
    if (s != NAT_OK) return number_error(r, s);
    unsigned grounds = 0;
    const char *category = "configuration", *detail = NULL;
    bool with_selection = false;
    if (!o->work || !o->construction) { ++grounds; detail = "missing-required-grant"; }
    if (!r->offered_box) { ++grounds; category = "admission"; detail = "unadmitted-handle"; }
    if (!strcmp(o->observer, "linked-exact")) {
        /* Translate an external observer request at intake. Operations retain integer origins. */
        bool known_definition = false;
        for (size_t i = 0; i < r->image->origin_count; ++i) {
            const m1_origin *origin = &r->image->origins[i];
            if (strcmp(r->image->definitions[origin->definition].name, o->select_definition)) continue;
            known_definition = true;
            if (!strcmp(origin->occurrence, o->select_occurrence)) r->selection = i;
        }
        if (m1_nat_zero(&r->selected_visit)) {
            ++grounds; category = "configuration"; detail = "selection-visit-out-of-range"; with_selection = true;
        }
        if (r->selection == SIZE_MAX) {
            bool structural = known_definition && !strcmp(o->select_occurrence, "entry");
            ++grounds; category = structural ? "admission" : "configuration";
            detail = structural ? "structural-selection" : "unknown-selected-occurrence"; with_selection = true;
        }
    }
    if (grounds > 1) return m1_fail(r, M1_INVALID, "several independent pre-entry grounds");
    if (grounds == 1) return m1_emit_report(r, category, detail, with_selection);
    s = m1_nat_copy(&r->w, &r->initial_w);
    if (s != NAT_OK) return number_error(r, s);
    r->admitted = true;
    return M1_OK;
}
