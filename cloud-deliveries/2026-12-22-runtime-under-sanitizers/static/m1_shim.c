/* Planted refusals of <stdio.h> for the M1 record sink, which writes with fwrite and fflush. Counted from 1.
     LOOM_FAIL_FWRITE=n  the n-th fwrite takes nothing.  LOOM_HALF_FWRITE=n  it takes half.  LOOM_FAIL_FFLUSH=n  the n-th fflush fails.
   Linked with -Wl,--wrap, so only the calls from Loom's own objects come here. */
#include <stdio.h>
#include <stdlib.h>
static long wrote,flushed;
static long env(const char *n) { const char *s=getenv(n); return s?atol(s):0; }
size_t __real_fwrite(const void *,size_t,size_t,FILE *); int __real_fflush(FILE *);
size_t __wrap_fwrite(const void *p,size_t a,size_t n,FILE *f) {
    ++wrote;
    if (wrote==env("LOOM_FAIL_FWRITE")) return 0;
    if (wrote==env("LOOM_HALF_FWRITE")) n/=2;
    return __real_fwrite(p,a,n,f);
}
int __wrap_fflush(FILE *f) {
    if (++flushed==env("LOOM_FAIL_FFLUSH")) return EOF;
    return __real_fflush(f);
}
