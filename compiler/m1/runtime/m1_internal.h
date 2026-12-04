#ifndef LOOM_M1_INTERNAL_H
#define LOOM_M1_INTERNAL_H
#include "m1_runtime.h"
#include "m1_nat.h"
#include <stdbool.h>
#include <stdint.h>

typedef enum { M1_NATURAL_BOX = 1 } m1_box_kind;
typedef struct {
    const char *key;
    m1_box_kind kind;
    size_t refs, width;
    m1_nat payload; /* All M1 boxes have natural kind. */
} m1_box;

typedef struct {
    size_t origin, ordinal, activation, visit, position, holder_activation, witness;
    m1_box *box;
    m1_value *owner;
    bool assigned;
} m1_ticket;

struct m1_frame {
    size_t def, activation, bound, arity, result_owner;
    m1_box *slots[2];
    size_t borrowed[2];
    m1_frame *parent;
    bool returned;
};
typedef struct {
    bool open;
    size_t origin, count, tickets[2];
} m1_arguments_state;
typedef struct {
    size_t origin, visit, incoming, prefix, binder_commit;
    unsigned requested_w, requested_c;
    m1_box *box;
    m1_frame *staged;
    bool paid;
    m1_nat available_after; /* private hold copy; uncommitted until publication */
} m1_event;

struct m1_run {
    const m1_image *image;
    const m1_offer *offer;
    FILE *sink;
    m1_status status;
    const char *diagnostic;
    bool admitted, admission_started, cut_projected, sampled, hold;
    size_t prefix, activations, selection;
    size_t *body_origin; /* Indexed by resolved definition, computed once from the image. */
    m1_nat initial_w, w, c, selected_w, selected_visit;
    m1_box **pool, **constants;
    size_t pooled;
    m1_box *offered_box;
    m1_frame root, *active;
    m1_arguments_state args;
    /* An acyclic subject reaches each origin at most once. Indexed by paid ordinal. */
    m1_ticket *ledger;
    size_t *visits;
#ifdef M1_DEVELOPMENT
    struct m1_audit *audit;
#endif
};
m1_status m1_fail(m1_run *r, m1_status code, const char *why);
m1_status m1_emit_event(m1_run *r, const m1_event *e);
m1_status m1_emit_report(m1_run *r, const char *category, const char *detail, bool selection);
m1_status m1_emit_projection(m1_run *r, const m1_box *box);

#ifdef M1_DEVELOPMENT
#include "m1_dev.h"
#define M1_LOG(r,action,ord,box,refs) m1_audit_note((r)->audit,action,ord,box,refs)
#define M1_FAULT_FRAME(r,e) ((r)->audit && (r)->audit->fail_frame && \
    (r)->audit->fail_origin == (e).origin && (r)->audit->fail_visit == (e).visit)
#else
#define M1_LOG(r,action,ord,box,refs) ((void)0)
#define M1_FAULT_FRAME(r,e) false
#endif
#endif
