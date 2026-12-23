/* The bodies of the stand-ins, and two switches for planted refusals of the host:
     LOOM_FAIL_ALLOC=n   the n-th allocation of the runtime gives NULL (counted from 1)
     LOOM_FAIL_ALLOC_ON=1  and every one after it too
     LOOM_FAIL_WRITE=n   the n-th WriteFile to stdout fails. LOOM_SHORT_WRITE=n: it takes half and says so
     LOOM_COUNT=path     at exit, write "allocations writes" there
   Allocations are caught with -Wl,--wrap, so only calls from Loom's own objects count. */
#define _GNU_SOURCE
#include "windows.h"
#include "io.h"
#include <errno.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
static size_t allocations,writes;
static long fail_at,fail_on,fail_write,short_write;
static const char *count_path;
static void leave(void) {
    if (!count_path) return;
    FILE *f=fopen(count_path,"w");
    if (f) { fprintf(f,"%zu %zu\n",allocations,writes); fclose(f); }
}
static long env(const char *n) { const char *s=getenv(n); return s?atol(s):0; }
__attribute__((constructor)) static void begin(void) {
    fail_at=env("LOOM_FAIL_ALLOC"); fail_on=env("LOOM_FAIL_ALLOC_ON");
    fail_write=env("LOOM_FAIL_WRITE"); short_write=env("LOOM_SHORT_WRITE");
    count_path=getenv("LOOM_COUNT");
    if (count_path) atexit(leave);
}
static int refused(void) {
    size_t n=++allocations;
    return fail_at && (n==(size_t)fail_at || (fail_on && n>(size_t)fail_at));
}
void *__real_malloc(size_t); void *__real_calloc(size_t,size_t); void *__real_realloc(void *,size_t);
void *__wrap_malloc(size_t n) { return refused()?NULL:__real_malloc(n); }
void *__wrap_calloc(size_t a,size_t b) { return refused()?NULL:__real_calloc(a,b); }
void *__wrap_realloc(void *p,size_t n) { return refused()?NULL:__real_realloc(p,n); }
int _setmode(int fd,int mode) { (void)fd; (void)mode; return 0x4000; }
BOOL WriteFile(HANDLE h,const void *p,DWORD n,DWORD *sent,void *o) {
    (void)o;
    size_t k=(intptr_t)h==1?++writes:0; /* the ready byte and the live record are never refused */
    *sent=0;
    if (fail_write && k==(size_t)fail_write) return FALSE;
    if (short_write && k==(size_t)short_write) n/=2;
    while (*sent<n) {
        ssize_t w=write((int)(intptr_t)h,(const char *)p+*sent,n-*sent);
        if (w<0 && errno==EINTR) continue;
        if (w<=0) return FALSE;
        *sent+=(DWORD)w;
    }
    return TRUE;
}
BOOL CloseHandle(HANDLE h) { return close((int)(intptr_t)h)==0; }
BOOL SetNamedPipeHandleState(HANDLE h,DWORD *m,DWORD *a,DWORD *b) { (void)h; (void)m; (void)a; (void)b; return TRUE; }
DWORD GetEnvironmentVariableA(const char *name,char *out,DWORD size) {
    const char *s=getenv(name);
    if (!s) return 0;
    size_t n=strlen(s);
    if (n>=size) return (DWORD)n+1;
    memcpy(out,s,n+1);
    return (DWORD)n;
}
