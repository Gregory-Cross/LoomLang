#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <string.h>
#include "m1_internal.h"
#include "live.h"

/* One child, one offer. Only S1 writes held and walk. Ordinary acquisition
   and release stop there. Close writes only its own two counts and totals.
   The static totals after teardown are S2, including late physical frees. */
typedef struct {
    uint64_t acquired, released, pool, pool_released, backstop, teardown;
    uint64_t final_in, final_out, allocated, freed;
    uint64_t held, walk, bytes;
#ifdef LOOM_A1
    uint64_t published;
    int failed;
#endif
    enum { OK_COUNT = 1, INCONSISTENT, NEGATIVE, OVERFLOWED } fault;
} counts;
/* Start in initialized data. The retained assembly reader requires a
   labelled contribution for this storage. All counters start at zero. */
static counts c = {.fault = OK_COUNT};
static const char *const evidence[] = {
    [OK_COUNT] = "ok", "inconsistent-snapshot", "negative-balance", "counter-overflow"
};

static void add(uint64_t *p, uint64_t n)
{
    if (n > UINT64_MAX - *p) {
        *p = UINT64_MAX;
        c.fault = OVERFLOWED;
    } else {
        *p += n;
    }
}

static void inc(uint64_t *p) { add(p, 1); }
#ifdef LOOM_A1
void live_transport(uint64_t published, int failed)
{
    c.published = published;
    c.failed = failed;
}
/* The walk met a freed block, or a live block with an empty slot. */
void live_inconsistent(void)
{
    if (c.fault == OK_COUNT) c.fault = INCONSISTENT;
}
#endif
void live_stdout(size_t n) { add(&c.bytes, n); }
void live_allocated(void) { inc(&c.allocated); }
void live_freed(void) { inc(&c.freed); }
void live_acquire(void) { inc(&c.acquired); inc(&c.final_in); }
void live_pool_acquire(void) { inc(&c.pool); inc(&c.final_in); }

static void negative(void)
{
    if (c.fault < NEGATIVE) c.fault = NEGATIVE;
}

static void debit(uint64_t *out)
{
    inc(out);
    inc(&c.final_out);
}

void live_release(void)
{
    if (c.released < c.acquired) debit(&c.released);
    else negative();
}

void live_backstop(void)
{
    if (c.backstop < c.held) debit(&c.backstop);
    else negative();
}

#ifdef LOOM_A1
/* A pool block that dies before close. Only a wrong count can bring this. */
void live_pool_release(void)
{
    if (c.pool_released < c.pool) debit(&c.pool_released);
    else negative();
}
#endif
void live_pool_close(void)
{
    if (c.pool_released <= c.pool && c.teardown < c.pool - c.pool_released)
        debit(&c.teardown);
    else negative();
}

void live_snapshot(const m1_run *r)
{
    /* No dereference of a possibly expired holder. No maintained walk. */
    uint64_t seen = 0;
    for (size_t i = r->prefix; i != 0; --i)
        if (r->ledger[i].owner) inc(&seen);
    live_walk(seen);
}

void live_walk(size_t seen)
{
    c.walk = seen;
    if (c.acquired < c.released || c.pool < c.pool_released) {
        negative();
    } else {
        c.held = c.acquired - c.released;
        if (c.walk != c.held && c.fault == OK_COUNT) c.fault = INCONSISTENT;
    }
}

/* Fixed byte storage. A record that does not fit is never sent. */
typedef struct { char data[4096]; size_t n; bool bad; } line;
/* One single-threaded child sends one record. The loader supplies the
   initial zeroes, including the cursor and overflow flag. */
line loom_a1_live_line = {0};
static void byte(line *l, char ch)
{
    if (l->n == sizeof l->data) l->bad = true;
    else l->data[l->n++] = ch;
}
static void text(line *l, const char *s)
{
    while (*s && !l->bad) byte(l, *s++);
}
static void quoted(line *l, const char *s)
{
    const char hex[] = "0123456789abcdef";
    if (!s) { text(l, "null"); return; }
    byte(l, '"');
    while (*s && !l->bad) {
        unsigned char b = (unsigned char)*s++;
        if (b < 32) {
            text(l, "\\u00");
            byte(l, hex[b >> 4]); byte(l, hex[b & 15]);
        } else {
            if (b == '"' || b == '\\') byte(l, '\\');
            byte(l, (char)b);
        }
    }
    byte(l, '"');
}
static void number(line *l, uint64_t n)
{
    char digits[20];
    size_t used = 0;
    do {
        digits[used++] = (char)('0' + n % 10);
        n /= 10;
    } while (n);
    while (used) byte(l, digits[--used]);
}

static void record(line *l, const char *challenge, m1_status status, const m1_offer *o)
{
    static const char *const names[] = {
        [M1_OK]="ok", [M1_WORK_CUT]="work-cut", [M1_REPORT]="report",
        [M1_INVALID]="invalid", [M1_INCOMPLETE]="incomplete",
        [M1_INJECTED]="injected", [M1_DONE]="done"
    };
    text(l, "{\"backstop_releases\":"); number(l, c.backstop);
    text(l, ",\"blocks_allocated\":"); number(l, c.allocated);
    text(l, ",\"blocks_freed\":"); number(l, c.freed);
    text(l, ",\"challenge\":"); quoted(l, challenge);
#ifdef LOOM_A1
    text(l, ",\"edition\":\"M2-live-2\"");
#else
    text(l, ",\"edition\":\"M2-live-1\"");
#endif
    text(l, ",\"evidence\":"); quoted(l, evidence[c.fault]);
    text(l, ",\"final_acquired\":"); number(l, c.final_in);
    text(l, ",\"final_released\":"); number(l, c.final_out);
    text(l, ",\"held_before_close\":"); number(l, c.held);
    text(l, ",\"held_by_walk\":"); number(l, c.walk);
    text(l, ",\"observer\":"); quoted(l, o ? o->observer : NULL);
    text(l, ",\"owners_acquired\":"); number(l, c.acquired);
    text(l, ",\"owners_released\":"); number(l, c.released);
    text(l, ",\"phase\":"); quoted(l, o ? "decoded" : "before-decode");
    text(l, ",\"pool_acquired\":"); number(l, c.pool);
    text(l, ",\"pool_released\":"); number(l, c.pool_released);
    text(l, ",\"pool_released_at_close\":"); number(l, c.teardown);
#ifdef LOOM_A1
    text(l, ",\"records_published\":"); number(l, c.published);
#endif
    text(l, ",\"status\":");
    if ((unsigned)status <= M1_DONE) quoted(l, names[status]);
    else quoted(l, "unknown");
    text(l, ",\"stdout_bytes\":"); number(l, c.bytes);
#ifdef LOOM_A1
    text(l, ",\"stdout_transport\":"); quoted(l, c.failed ? "failed" : "ok");
#endif
    text(l, ",\"subject\":"); quoted(l, o ? o->subject_sha256 : NULL);
    text(l, "}\n");
}

void live_send(m1_status status, const m1_offer *o)
{
    char handle[32], challenge[33];
    DWORD n = GetEnvironmentVariableA("LOOM_M2_LIVE", handle, sizeof handle);
    uintptr_t value = 0;
    if (!n || n >= sizeof handle) return;
    for (DWORD i = 0; i < n; ++i) {
        unsigned digit = (unsigned)(handle[i] - '0');
        if (digit > 9 || value > (UINTPTR_MAX - digit) / 10) return;
        value = value * 10 + digit;
    }
    HANDLE pipe = (HANDLE)value;
    DWORD mode = PIPE_NOWAIT, sent = 0;
    if (GetEnvironmentVariableA("LOOM_M2_CHALLENGE", challenge, sizeof challenge) == 32 &&
        SetNamedPipeHandleState(pipe, &mode, NULL, NULL)) {
        line *l = &loom_a1_live_line;
        record(l, challenge, status, o);
        /* A short or failed write is final. Never retry, wait or diagnose. */
        if (!l->bad) (void)WriteFile(pipe, l->data, (DWORD)l->n, &sent, NULL);
    }
    CloseHandle(pipe);
}
