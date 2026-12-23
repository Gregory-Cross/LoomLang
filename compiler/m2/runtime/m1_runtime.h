#ifndef LOOM_M1_RUNTIME_H
#define LOOM_M1_RUNTIME_H

#include <stddef.h>
#include <stdio.h>

typedef struct m1_run m1_run;
typedef struct m1_frame m1_frame;
/* An owner has a stable address. Move with m1_return_value. Never copy it. */
typedef struct { m1_run *run; size_t ordinal; } m1_value;
typedef enum { M1_OK, M1_WORK_CUT, M1_REPORT, M1_INVALID, M1_INCOMPLETE,
               M1_INJECTED, M1_DONE } m1_status;
typedef enum { M1_ENTRY, M1_LOCAL, M1_LITERAL, M1_CALL } m1_op;

typedef struct { const char *name; size_t arity; const char *formal[2]; } m1_definition;
typedef struct {
    m1_op op;
    size_t definition;
    const char *occurrence, *label;
    /* Local: formal slot. Literal: constant index. Call: binary callee definition. */
    size_t operand, child[2]; /* child indexes address origins, in source order */
} m1_origin;
typedef struct {
    const char *key, *decimal;
#ifdef LOOM_A2
    size_t first, arity; /* a tuple has no decimal. Its labels are slots[first] and on */
#endif
#ifdef LOOM_A3
    const char *bits;                    /* a binary natural has no decimal either: its digits, the lowest first */
    const char *choice, *count, *number; /* a case. Its payload is its one slot */
#endif
} m1_natural_entry;
typedef struct { const char *handle, *reference; } m1_admission;
#ifdef LOOM_A3
typedef struct { const char *name, *count; } m1_choice; /* the count is a decimal text, since it can exceed a machine word */
#endif
typedef struct {
    const char *subject_sha256, *profile;
    size_t entry_origin;
    const m1_definition *definitions; size_t definition_count;
    const m1_origin *origins; size_t origin_count;
    const m1_natural_entry *constants; size_t constant_count;
} m1_image;
typedef struct {
    const char *subject_sha256, *batch, *start, *observer;
    const char *admission, *admission_map, *build, *canonical, *hash, *profile;
    const char *export_name, *program, *schedule, *scope, *offered;
    const char *select_definition, *select_occurrence, *select_visit;
#ifdef LOOM_A1
    const char *reading, *fixture_key, *statement, *accept, *reject;
    /* A scheduled stop. Then schedule is NULL. */
    const char *stop_after, *stop_cause, *stop_definition, *stop_occurrence, *stop_visit;
#endif
    const char *work, *construction; /* NULL means absent, "0" means present. */
    const m1_natural_entry *pool; size_t pool_count;
#ifdef LOOM_A2
    const char *const *slots; size_t slot_count;
#endif
#ifdef LOOM_A3
    const m1_choice *declared; size_t declared_count; /* as written */
    const char *const *builtin; size_t builtin_count; /* the reserved labels */
#endif
    const m1_admission *admissions; size_t admission_count;
} m1_offer;

/* The checked image, decoded offer and binary output sink outlive the run.
   On any status close a non-NULL run. All output cells initially contain zero. */
m1_status m1_open(m1_run **run, const m1_image *image, const m1_offer *offer, FILE *records);
m1_status m1_admit(m1_run *run);
m1_status m1_enter(m1_run *run, size_t origin, m1_frame **root);
m1_status m1_arguments(m1_run *run, m1_frame *caller, size_t call_origin);
m1_status m1_local(m1_run *run, m1_frame *frame, size_t origin, size_t slot, m1_value *out);
m1_status m1_literal(m1_run *run, m1_frame *frame, size_t origin, size_t constant, m1_value *out);
m1_status m1_call(m1_run *run, m1_frame *caller, size_t origin,
                  m1_value *first, m1_value *second, m1_frame **callee);
m1_status m1_return_value(m1_run *run, m1_frame *from, m1_value *source, m1_value *out);
m1_status m1_leave(m1_run *run, m1_frame **frame); /* unwind before dropping its arguments */
m1_status m1_release(m1_run *run, m1_value *value); /* an empty acquisition is inert */
m1_status m1_project(m1_run *run, const m1_value *result); /* NULL for a work cut */
const char *m1_diagnostic(const m1_run *run);
void m1_close(m1_run *run);

/* The whole run of the program in this image. `diagnostic` gets a static text, or NULL. */
m1_status m1_program_run(const m1_offer *offer, FILE *records, const char **diagnostic);
#endif
