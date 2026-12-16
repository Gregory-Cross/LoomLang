#ifndef LOOM_M1_DEV_H
#define LOOM_M1_DEV_H
#ifndef M1_DEVELOPMENT
#error This owner-account interface is for development builds only
#endif
#include "m1_runtime.h"
#include <stdbool.h>
typedef struct m1_audit {
    bool fail_frame;
    size_t fail_origin, fail_visit;
    void (*state)(void *context, const char *where, size_t prefix, size_t activations,
                  bool hold, const char *settled_w, const char *construction);
    void (*record)(void *context, const char *action, size_t ordinal, const char *reference,
                   size_t owners);
    void *context;
} m1_audit;
bool m1_audit_state(m1_run *run, const char *where);
void m1_audit_attach(m1_run *run, m1_audit *audit);
void m1_audit_note(m1_audit *audit, const char *action, size_t ordinal, const char *ref, size_t owners);
#endif
