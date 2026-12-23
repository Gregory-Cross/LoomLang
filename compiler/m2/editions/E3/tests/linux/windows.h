/* Stand-in for the few Windows calls of child.c, live.c and a1_records.c on Linux. A HANDLE is a file descriptor. */
#ifndef LINUX_WINDOWS_H
#define LINUX_WINDOWS_H
#define _GNU_SOURCE 1
#include <errno.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
typedef void *HANDLE; typedef uint32_t DWORD; typedef int BOOL;
#define PIPE_NOWAIT 1u
#define INVALID_HANDLE_VALUE ((HANDLE)(intptr_t)-1)
extern int fileno(FILE *);
static inline __attribute__((unused)) DWORD GetEnvironmentVariableA(const char *n, char *b, DWORD size)
{ const char *v=getenv(n); if (!v) return 0; size_t k=strlen(v); if (k>=size) return (DWORD)k+1; memcpy(b,v,k+1); return (DWORD)k; }
static inline __attribute__((unused)) BOOL WriteFile(HANDLE h, const void *b, DWORD n, DWORD *sent, void *o)
{ (void)o; ssize_t k; do k=write((int)(intptr_t)h,b,n); while (k<0 && errno==EINTR); *sent=k<0?0:(DWORD)k; return k>=0; }
static inline __attribute__((unused)) BOOL CloseHandle(HANDLE h) { return !close((int)(intptr_t)h); }
static inline __attribute__((unused)) BOOL SetNamedPipeHandleState(HANDLE h, DWORD *m, void *a, void *b) { (void)h; (void)m; (void)a; (void)b; return 1; }
#endif
