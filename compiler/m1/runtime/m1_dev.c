#include "m1_internal.h"

#ifdef M1_DEVELOPMENT
#include <stdlib.h>
bool m1_audit_state(m1_run *r, const char *where) {
    if (!r->admitted || !r->audit || !r->audit->state) return true;
    char *w = NULL, *c = NULL;
    bool ok = m1_nat_decimal(&r->w, &w) == NAT_OK && m1_nat_decimal(&r->c, &c) == NAT_OK;
    if (ok) r->audit->state(r->audit->context, where, r->prefix, r->activations, r->hold, w, c);
    free(w); free(c);
    return ok;
}

void m1_audit_attach(m1_run *r, m1_audit *audit) { r->audit = audit; }
void m1_audit_note(m1_audit *audit, const char *action, size_t ordinal,
                   const char *ref, size_t owners) {
    if (audit && audit->record) audit->record(audit->context, action, ordinal, ref, owners);
}
#endif
