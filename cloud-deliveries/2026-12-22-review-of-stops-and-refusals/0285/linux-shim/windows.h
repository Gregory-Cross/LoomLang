/* Just the names that child.c, live.c and a1_records.c use of Windows, on Linux. For a reviewer's trial only, not the pinned build. */
#ifndef SHIM_WINDOWS_H
#define SHIM_WINDOWS_H
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <stdio.h>
#include <unistd.h>
typedef unsigned long DWORD; typedef int BOOL; typedef void *HANDLE;
#define PIPE_NOWAIT 1
static inline DWORD GetEnvironmentVariableA(const char *n, char *b, DWORD size) {
    const char *v = getenv(n); size_t l = v ? strlen(v) : 0;
    if (!v) return 0;
    if (l >= size) return l + 1;
    memcpy(b, v, l + 1); return l;
}
static inline BOOL WriteFile(HANDLE h, const void *p, DWORD n, DWORD *sent, void *o) {
    (void)o; ssize_t k = write((int)(uintptr_t)h, p, n); *sent = k < 0 ? 0 : (DWORD)k; return k >= 0;
}
static inline BOOL CloseHandle(HANDLE h) { return close((int)(uintptr_t)h) == 0; }
static inline BOOL SetNamedPipeHandleState(HANDLE h, DWORD *m, void *a, void *b) { (void)h;(void)m;(void)a;(void)b; return 1; }
#define _O_BINARY 0
#define _setmode(f, m) ((void)(f), 0)
#define _fileno fileno
#define _get_osfhandle(f) ((intptr_t)(f))
#endif
