/* Review shim, Linux only: the few Windows names that a1_records.c, live.c and child.c use. A handle is a file descriptor. */
#ifndef SHIM_WINDOWS_H
#define SHIM_WINDOWS_H
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef void *HANDLE; typedef uint32_t DWORD; typedef int BOOL;
#define PIPE_NOWAIT 1
#define UNUSED_SHIM __attribute__((unused))
extern long write(int,const void *,unsigned long);
static UNUSED_SHIM BOOL WriteFile(HANDLE h,const void *p,DWORD n,DWORD *sent,void *o) {
    (void)o; long k=write((int)(intptr_t)h,p,n); *sent=k<0?0:(DWORD)k; return k>=0; }
static UNUSED_SHIM BOOL CloseHandle(HANDLE h) { (void)h; return 1; }
static UNUSED_SHIM BOOL SetNamedPipeHandleState(HANDLE h,DWORD *m,void *a,void *b) { (void)h; (void)m; (void)a; (void)b; return 1; }
static UNUSED_SHIM DWORD GetEnvironmentVariableA(const char *k,char *b,size_t n) {
    const char *v=getenv(k); size_t s=v?strlen(v):0; if (!v) return 0; if (s>=n) return (DWORD)(s+1); memcpy(b,v,s+1); return (DWORD)s; }
#endif
