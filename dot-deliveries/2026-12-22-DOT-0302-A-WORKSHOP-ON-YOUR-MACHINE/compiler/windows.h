#ifndef DOT_POSIX_WINDOWS_H
#define DOT_POSIX_WINDOWS_H
/* Thin Linux transport stand-in for only this ordinary child smoke run.
   HANDLE values are inherited POSIX file descriptors, not Windows handles. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/types.h>
#include <limits.h>
typedef uintptr_t HANDLE;
typedef uint32_t DWORD;
typedef int BOOL;
#define PIPE_NOWAIT 1
static inline DWORD GetEnvironmentVariableA(const char *name, char *dst, DWORD capacity) {
    const char *s = getenv(name);
    if (!s) return 0;
    size_t n = strlen(s);
    if (n >= capacity) return (DWORD)(n + 1);
    memcpy(dst, s, n + 1);
    return (DWORD)n;
}
static inline BOOL WriteFile(HANDLE h, const void *p, DWORD n, DWORD *sent, void *overlapped) {
    *sent = 0;
    if (overlapped || h > INT_MAX) return 0;
    ssize_t k = write((int)h, p, n);
    if (k < 0) return 0;
    *sent = (DWORD)k;
    return 1;
}
static inline BOOL CloseHandle(HANDLE h) {
    return h <= INT_MAX && close((int)h) == 0;
}
/* This smoke run does not request a live side channel. No Windows named-pipe
   semantics supplied. An attempted unsupported named-pipe mode fails closed. */
static inline BOOL SetNamedPipeHandleState(HANDLE h, DWORD *mode, void *a, void *b) {
    (void)h; (void)mode; (void)a; (void)b;
    return 0;
}
#endif
