/* Counts, logs and refuses requests for storage. Linked with --wrap. FAIL_AT=n: the n-th request fails. FAIL_ON=1: all later ones too.
   OUT_LIMIT=n: stdout takes n bytes. HEAP_LOG=fd: one line for each request, and at the end what was not given back. */
#define _GNU_SOURCE
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
long shim_out_limit = -1;
void *__real_malloc(size_t); void *__real_calloc(size_t, size_t); void *__real_realloc(void *, size_t); void __real_free(void *);
static long n, at, on, fd = -1, held, refused;
__attribute__((constructor)) static void start(void) {
    char *s;
    if ((s = getenv("FAIL_AT"))) at = atol(s);
    if ((s = getenv("FAIL_ON"))) on = atol(s);
    if ((s = getenv("OUT_LIMIT"))) shim_out_limit = atol(s);
    if ((s = getenv("HEAP_LOG"))) fd = atol(s);
}
static int no(void) { ++n; int bad = at && (n == at || (on && n > at)); refused += bad; return bad; }
static void say(char k, size_t a, void *was, void *p) { if (fd >= 0) dprintf((int)fd, "%c %zu %p %p\n", k, a, was, p); }
void *__wrap_malloc(size_t a) { void *p = no() ? NULL : __real_malloc(a); held += !!p; say('m', a, NULL, p); return p; }
void *__wrap_calloc(size_t a, size_t b) { void *p = no() ? NULL : __real_calloc(a, b); held += !!p; say('c', a * b, NULL, p); return p; }
void *__wrap_realloc(void *o, size_t a) { void *p = no() ? NULL : __real_realloc(o, a); held += p && !o; say('r', a, o, p); return p; }
void __wrap_free(void *p) { held -= !!p; if (p) say('f', 0, p, NULL); __real_free(p); }
__attribute__((destructor)) static void end(void) { if (fd >= 0) dprintf((int)fd, "end %ld %ld %ld\n", n, held, refused); }
