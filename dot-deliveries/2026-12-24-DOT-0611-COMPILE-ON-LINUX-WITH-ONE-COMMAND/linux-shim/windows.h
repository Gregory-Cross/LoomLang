/* Linux transport compatibility for this experiment only.
   No Windows gate, identity attestation, PE or live-channel claim.
   Handle = owned POSIX descriptor; blocking byte pipe writes. */
#ifndef DOT606_LINUX_WINDOWS_H
#define DOT606_LINUX_WINDOWS_H
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <errno.h>
typedef intptr_t HANDLE;
typedef uint32_t DWORD;
typedef int BOOL;
#define PIPE_NOWAIT 1u
static inline DWORD GetEnvironmentVariableA(const char *name,char *out,DWORD cap) {
    /* Only this experiment's own child-local readiness variable is supplied.
       Optional live evidence is deliberately not collected. */
    if (strcmp(name,"LOOM_M1_READY")) return 0;
    const char *s=getenv(name);
    if (!s) return 0;
    size_t n=strlen(s);
    if (n>=cap) return (DWORD)(n+1);
    memcpy(out,s,n+1); return (DWORD)n;
}
static inline BOOL WriteFile(HANDLE h,const void *data,DWORD n,DWORD *sent,void *unused) {
    (void)unused;
    const unsigned char *p=data;
    *sent=0;
    /* POSIX may split a successful blocking pipe transfer. Complete the
       requested transfer or report the precise accepted prefix on error.
       No retry after a failed/zero transfer other than EINTR. */
    while (*sent<n) {
        ssize_t v=write((int)h,p+*sent,n-*sent);
        if (v<0 && errno==EINTR) continue;
        if (v<=0) return 0;
        *sent+=(DWORD)v;
    }
    return 1;
}
static inline BOOL CloseHandle(HANDLE h) { return close((int)h)==0; }
/* Live channel intentionally absent, so this is not reached. */
static inline BOOL SetNamedPipeHandleState(HANDLE h,DWORD *mode,void *a,void *b) {
    (void)h;(void)mode;(void)a;(void)b;return 0;
}
#endif
