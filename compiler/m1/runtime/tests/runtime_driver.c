/* A test caller, built separately from generated subjects. No reference interpreter is linked. */
#include "m1_runtime.h"
#include "m1_nat.h"
#ifdef M1_DEVELOPMENT
#include "m1_dev.h"
#endif

#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef enum { TEST_P1, TEST_P2, TEST_P4, TEST_P01, TEST_P02 } test_shape;
typedef struct { const m1_image *image; test_shape shape; m1_offer offer; } test_case;
#include "m1_test_inputs.h"

static bool is(const char *mode, const char *name) { return !strcmp(mode, name); }

#ifdef M1_DEVELOPMENT
static void audit_state(void *ctx, const char *where, size_t prefix, size_t activations,
                        bool hold, const char *w, const char *c) {
    fprintf(ctx, "%s\t%zu\t%zu\t%d\t%s\t%s\n",where,prefix,activations,(int)hold,w,c);
}
static void audit_row(void *ctx, const char *action, size_t ordinal, const char *key, size_t owners) {
    fprintf(ctx, "%s\t%zu\t%s\t%zu\n", action, ordinal, key ? key : "-", owners);
}
#endif

static m1_status callee_body(m1_run *r, m1_frame *f, m1_value *out, m1_value *substitute, const char *mode) {
    m1_value body = {0};
    m1_status s = m1_local(r, f, 4, is(mode, "wrong-slot") ? 1 : 0, &body);
    if (s == M1_OK) s = m1_return_value(r, f, substitute ? substitute : &body, out);
    m1_release(r, &body);
    return s;
}

/* Same selected input, paid ordinal, source, activation, position and box value.
   The first argument below belongs to a different live run. */
static m1_status foreign_call(m1_run *r, m1_frame *root, m1_value *second, m1_frame **child) {
    const test_case *same = &cases[CASE_ALIAS];
    FILE *file = fopen("foreign-run.jsonl", "wb");
    if (!file) return M1_INCOMPLETE;
    m1_run *other = NULL;
    m1_frame *other_root = NULL;
    m1_value paid = {0};
    m1_status s = m1_open(&other, same->image, &same->offer, file);
    if (s == M1_OK) s = m1_admit(other);
    if (s == M1_OK) s = m1_enter(other, 0, &other_root);
    if (s == M1_OK) s = m1_arguments(other, other_root, 1);
    if (s == M1_OK) s = m1_local(other, other_root, 2, 0, &paid);
    if (s == M1_OK) s = m1_call(r, root, 1, &paid, second, child);
    if (other) m1_release(other, &paid);
    m1_close(other);
    if (fclose(file) != 0) return M1_INCOMPLETE;
    return s;
}

static m1_status call_body(m1_run *r, m1_frame *root, bool reversed, m1_value *out,
                           m1_value args[2], const char *mode) {
    m1_value *a = &args[0], *b = &args[1], result = {0};
    m1_frame *child = NULL;
    if (is(mode, "body-from-first")) return m1_local(r, root, 2, 0, a);
    if (is(mode, "body-from-second")) return m1_literal(r, root, 3, 0, b);
    m1_status s = m1_arguments(r, root, 1);
    if (s == M1_OK) {
        if (reversed || is(mode, "out-of-order")) s = m1_literal(r, root, 3, 0, a);
        else s = m1_local(r, root, 2, 0, a);
    }
    if (s == M1_OK) {
        if (reversed) s = m1_local(r, root, 2, 0, b);
        else s = m1_literal(r, root, 3, 0, b);
    }
    if (s == M1_OK) {
        m1_value copied = *a; /* Deliberately invalid owning cell for this control. */
        if (is(mode, "duplicate") || is(mode, "duplicate-cut"))
            s = m1_call(r, root, 1, a, a, &child);
        else if (is(mode, "foreign")) s = foreign_call(r, root, b, &child);
        else if (is(mode, "swap")) s = m1_call(r, root, 1, b, a, &child);
        else if (is(mode, "copy")) s = m1_call(r, root, 1, &copied, b, &child);
        else s = m1_call(r, root, 1, a, b, &child);
    }
    if (s == M1_OK && is(mode, "still-borrowed")) s = m1_release(r, a);
    m1_value *callee_substitute = NULL;
    if (is(mode, "callee-first")) callee_substitute = a;
    if (is(mode, "callee-second")) callee_substitute = b;
    if (s == M1_OK) s = callee_body(r, child, &result, callee_substitute, mode);
    m1_leave(r, &child);
    if (s == M1_OK) {
        m1_value copy = result;
        m1_value *source = &result;
        if (is(mode, "root-first")) source = a;
        if (is(mode, "root-second")) source = b;
        if (is(mode, "root-copy")) source = &copy;
        s = m1_return_value(r, root, source, out);
    }
    m1_release(r, &result);
    if (!is(mode, "project-second")) m1_release(r, b);
    if (!is(mode, "project-first")) m1_release(r, a);
    return s;
}

static m1_status body(m1_run *r, m1_frame *root, test_shape shape, m1_value *out,
                      m1_value args[2], const char *mode) {
    if (shape == TEST_P01 || shape == TEST_P02) return call_body(r, root, shape == TEST_P02, out, args, mode);
    m1_value v = {0};
    m1_status s = shape == TEST_P1 ? m1_local(r, root, 1, 0, &v) : m1_literal(r, root, 1, 0, &v);
    if (s == M1_OK) s = m1_return_value(r, root, &v, out);
    m1_release(r, &v);
    return s;
}

static void alter_offer(m1_offer *o, const char *mode) {
    static const m1_natural_entry changed_literal[] = {{"v0","0"},{"v1","6"}};
    static const m1_natural_entry duplicate_pool[] = {{"v0","5"},{"other","5"}};
    static const m1_admission dangling[] = {{"i1","v0"},{"unused","absent"}};
    if (is(mode, "duplicate-cut")) o->work = "3";
    if (is(mode, "two-grounds")) { o->work = NULL; o->offered = "absent"; }
    if (is(mode, "missing-c")) o->construction = NULL;
    if (is(mode, "bad-decimal")) o->work = "01";
    if (is(mode, "bad-subject")) o->subject_sha256 = "";
    if (is(mode, "literal-mismatch")) { o->pool = changed_literal; o->pool_count = 2; }
    if (is(mode, "duplicate-value")) { o->pool = duplicate_pool; o->pool_count = 2; }
    if (is(mode, "dangling")) { o->admissions = dangling; o->admission_count = 2; }
    if (is(mode, "ordinary-selector") || is(mode, "two-selector-grounds")) {
        o->select_definition = "absent"; o->select_visit = "0";
        o->observer = is(mode, "ordinary-selector") ? "ordinary" : "linked-exact";
    }
    if (is(mode, "wide-grants")) {
        o->work = "79228162514264337593543950336";
        o->construction = "170141183460469231731687303715884105731";
        o->select_visit = "18446744073709551617"; o->observer = "linked-exact";
    }
}

static bool run_case(size_t i, const test_case *tc, const char *mode, m1_status expected) {
    m1_offer o = tc->offer;
    alter_offer(&o, mode);
    char file[64];
    snprintf(file, sizeof file, "case-%03zu.jsonl", i);
    FILE *sink = fopen(file, "wb");
    if (!sink) return false;
    m1_run *r = NULL;
    m1_status s = m1_open(&r, tc->image, &o, sink);
#ifdef M1_DEVELOPMENT
    snprintf(file, sizeof file, "case-%03zu.audit", i);
    FILE *ledger = fopen(file, "wb");
    if (!ledger) { m1_close(r); fclose(sink); return false; }
    m1_audit audit = {.fail_frame=is(mode,"allocation"), .fail_origin=1, .fail_visit=1,
                      .state=audit_state, .record=audit_row, .context=ledger};
    if (r) m1_audit_attach(r, &audit);
#endif
    m1_frame *root = NULL;
    m1_value result = {0}, args[2] = {0};
    if (s == M1_OK) s = m1_admit(r);
    if (s == M1_OK) s = m1_enter(r, 0, &root);
    if (s == M1_OK) s = body(r, root, tc->shape, &result, args, mode);
    if (r) m1_leave(r, &root);
    if (s == M1_OK && is(mode,"early-drop")) m1_release(r, &result);
    if (s == M1_OK || s == M1_WORK_CUT) {
        m1_value copy = result;
        const m1_value *source = &result;
        if (is(mode, "project-first")) source = &args[0];
        if (is(mode, "project-second")) source = &args[1];
        if (is(mode, "project-copy")) source = &copy;
        s = m1_project(r, s == M1_OK ? source : NULL);
    }
    if (r) { m1_release(r, &args[1]); m1_release(r, &args[0]); }
    if (r) s = m1_release(r, &result);
    const char *why = m1_diagnostic(r);
    bool audit_ok = true;
#ifdef M1_DEVELOPMENT
    if (r) audit_ok = m1_audit_state(r, "before-close");
#endif
    m1_close(r);
    bool ok = fclose(sink) == 0;
#ifdef M1_DEVELOPMENT
    if (fclose(ledger) != 0) ok = false;
#endif
    printf("%zu\t%s\t%d\t%s\n", i, mode, (int)s, why ? why : "-");
    return audit_ok && ok && (s == expected || (is(mode,"roster") && s == M1_REPORT));
}

static bool naturals(void) {
    static const struct { const char *input; size_t bits; } cases_nat[] = {
        {"0",1}, {"1",1}, {"4294967295",32}, {"4294967296",33},
        {"18446744073709551616",65}, {"340282366920938463463374607431768211456",129}
    };
    for (size_t i = 0; i < sizeof cases_nat / sizeof cases_nat[0]; ++i) {
        m1_nat n = {0}; char *s = NULL; size_t bits = 0;
        bool ok = m1_nat_parse(&n,cases_nat[i].input) == NAT_OK &&
                  m1_nat_width(&n,&bits) == NAT_OK && bits == cases_nat[i].bits &&
                  m1_nat_decimal(&n,&s) == NAT_OK && !strcmp(s,cases_nat[i].input);
        free(s); m1_nat_clear(&n);
        if (!ok) return false;
    }
    const char *bad[] = {"", "00", "-1", "+1", " 5", "1.0"};
    for (size_t i = 0; i < sizeof bad / sizeof bad[0]; ++i) {
        m1_nat n = {0};
        if (m1_nat_parse(&n,bad[i]) != NAT_INVALID || n.limbs) return false;
    }
    return true;
}

int main(void) {
    static const struct { size_t base; const char *mode; m1_status status; } extra[] = {
        {CASE_ALIAS,"early-drop",M1_INVALID}, {CASE_ALIAS,"duplicate",M1_INVALID},
        {CASE_ALIAS,"duplicate-cut",M1_INVALID}, {CASE_ALIAS,"swap",M1_INVALID},
        {CASE_ALIAS,"foreign",M1_INVALID}, {CASE_ALIAS,"copy",M1_INVALID}, {CASE_ALIAS,"still-borrowed",M1_INVALID},
        {CASE_ALIAS,"wrong-slot",M1_INVALID}, {CASE_ALIAS,"out-of-order",M1_INVALID},
        {CASE_LOCAL,"two-grounds",M1_INVALID}, {CASE_LOCAL,"missing-c",M1_REPORT},
        {CASE_LOCAL,"bad-decimal",M1_INVALID}, {CASE_LOCAL,"bad-subject",M1_INVALID},
        {CASE_LITERAL,"literal-mismatch",M1_INVALID}, {CASE_LOCAL,"duplicate-value",M1_INVALID},
        {CASE_LOCAL,"dangling",M1_INVALID}, {CASE_LOCAL,"ordinary-selector",M1_DONE},
        {CASE_LOCAL,"two-selector-grounds",M1_INVALID}, {CASE_EARLY,"wide-grants",M1_DONE},
#ifdef M1_DEVELOPMENT
        {CASE_ALIAS,"allocation",M1_INJECTED},
#endif
        {CASE_ALIAS,"root-first",M1_INVALID}, {CASE_ALIAS,"root-second",M1_INVALID},
        {CASE_ALIAS,"project-first",M1_INVALID}, {CASE_ALIAS,"project-second",M1_INVALID},
        {CASE_ALIAS,"callee-first",M1_INVALID}, {CASE_ALIAS,"callee-second",M1_INVALID},
        {CASE_ALIAS,"root-copy",M1_INVALID}, {CASE_ALIAS,"project-copy",M1_INVALID},
        {CASE_ALIAS,"body-from-first",M1_INVALID}, {CASE_ALIAS,"body-from-second",M1_INVALID},
    };
    if (!naturals()) return 1;
    bool ok = true;
    size_t n = sizeof cases / sizeof cases[0];
    for (size_t i = 0; i < n; ++i)
        if (!run_case(i,&cases[i],"roster",M1_DONE)) ok = false;
    for (size_t j = 0; j < sizeof extra / sizeof extra[0]; ++j)
        if (!run_case(n+j,&cases[extra[j].base],extra[j].mode,extra[j].status)) ok = false;
    return ok ? 0 : 1;
}
