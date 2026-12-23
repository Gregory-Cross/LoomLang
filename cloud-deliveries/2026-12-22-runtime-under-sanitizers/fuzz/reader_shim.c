/* The host for the reader's harness: ../shim/windows.h and io.h, kept in memory. No pipe and no file.
   Standard output takes at most reader_writes writes; the next one fails, as a closed pipe would, so an endless program ends. */
#define _GNU_SOURCE
#include "windows.h"
#include "io.h"
#include <stdlib.h>
#include <string.h>
size_t reader_writes=2000,reader_written,reader_allocations,reader_fail_at;
FILE *reader_copy; /* if set, what the program writes goes there too */
int reader_armed;  /* allocations count, and the one with number reader_fail_at is refused */
void *__real_malloc(size_t); void *__real_calloc(size_t,size_t); void *__real_realloc(void *,size_t);
static int refused(void) { return reader_armed && ++reader_allocations==reader_fail_at; }
void *__wrap_malloc(size_t n) { return refused()?NULL:__real_malloc(n); }
void *__wrap_calloc(size_t a,size_t b) { return refused()?NULL:__real_calloc(a,b); }
void *__wrap_realloc(void *p,size_t n) { return refused()?NULL:__real_realloc(p,n); }
int _setmode(int fd,int mode) { (void)fd; (void)mode; return 0x4000; }
BOOL WriteFile(HANDLE h,const void *p,DWORD n,DWORD *sent,void *o) {
    (void)o;
    *sent=0;
    if (h==(HANDLE)1 && ++reader_written>reader_writes) return FALSE;
    unsigned char sum=0; /* read every byte, so that memory sanitizer sees each */
    for (DWORD i=0;i<n;++i) sum=(unsigned char)(sum^((const unsigned char *)p)[i]);
    static volatile unsigned char seen;
    seen=sum?1:0; (void)seen;
    if (h==(HANDLE)1 && reader_copy) fwrite(p,1,n,reader_copy);
    *sent=n;
    return TRUE;
}
BOOL CloseHandle(HANDLE h) { (void)h; return TRUE; }
BOOL SetNamedPipeHandleState(HANDLE h,DWORD *m,DWORD *a,DWORD *b) { (void)h; (void)m; (void)a; (void)b; return TRUE; }
DWORD GetEnvironmentVariableA(const char *name,char *out,DWORD size) {
    const char *s=!strcmp(name,"LOOM_M1_READY")?"70":!strcmp(name,"LOOM_M2_LIVE")?"80":!strcmp(name,"LOOM_M2_CHALLENGE")?"00000000000000000000000000000000":NULL;
    if (!s) return 0;
    size_t n=strlen(s);
    if (n>=size) return (DWORD)n+1;
    memcpy(out,s,n+1);
    return (DWORD)n;
}
