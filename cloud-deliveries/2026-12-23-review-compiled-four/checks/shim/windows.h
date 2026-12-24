/* Linux stand-in for the few Windows calls of the runtime. Written for this review. */
#ifndef SHIM_WINDOWS_H
#define SHIM_WINDOWS_H
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
typedef uint32_t DWORD; typedef int BOOL; typedef void *HANDLE;
#define PIPE_NOWAIT 1
static inline DWORD GetEnvironmentVariableA(const char *n, char *out, DWORD size) {
    const char *v = getenv(n); if (!v) return 0;
    size_t k = strlen(v); if (k >= size) return (DWORD)k + 1;
    memcpy(out, v, k + 1); return (DWORD)k;
}
__attribute__((weak)) long shim_out_limit = -1; /* bytes that stdout takes before it fails, or -1 */
static inline BOOL WriteFile(HANDLE h, const void *p, DWORD n, DWORD *sent, void *o) {
    (void)o; DWORD want = n; int fd = (int)(intptr_t)h;
    if (fd == 1 && shim_out_limit >= 0) { if ((long)n > shim_out_limit) n = (DWORD)shim_out_limit; shim_out_limit -= n; }
    DWORD done = 0;
    while (done < n) { ssize_t k = write(fd, (const char *)p + done, n - done); if (k <= 0) break; done += (DWORD)k; }
    *sent = done; return done == want;
}
static inline BOOL CloseHandle(HANDLE h) { return !close((int)(intptr_t)h); }
static inline BOOL SetNamedPipeHandleState(HANDLE h, DWORD *m, void *a, void *b) { (void)h; (void)m; (void)a; (void)b; return 1; }
#endif
