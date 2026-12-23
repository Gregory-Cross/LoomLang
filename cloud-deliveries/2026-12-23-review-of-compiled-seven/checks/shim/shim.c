/* Bodies of the stand-ins for the few Windows calls of the runtime. Linux only, not part of Loom. */
#include "windows.h"
#include "io.h"
#include <errno.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
int _setmode(int fd,int mode) { (void)fd; (void)mode; return 0x4000; }
BOOL WriteFile(HANDLE h,const void *p,DWORD n,DWORD *sent,void *o) {
    (void)o; *sent=0;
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
