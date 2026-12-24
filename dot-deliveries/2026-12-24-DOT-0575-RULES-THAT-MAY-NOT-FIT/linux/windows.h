#ifndef DOT_WINDOWS
#define DOT_WINDOWS
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#define PIPE_NOWAIT 1
static inline int SetNamedPipeHandleState(void *h,const uint32_t *mode,void *a,void *b){(void)mode;(void)a;(void)b;return fcntl((int)(intptr_t)h,F_SETFL,O_NONBLOCK)==0;}
typedef uint32_t DWORD;
typedef int BOOL;
typedef void *HANDLE;
static inline DWORD GetEnvironmentVariableA(const char *n,char *out,DWORD size) {
    const char *v=getenv(n);if(!v)return 0;size_t k=strlen(v);if(k>=size)return (DWORD)(k+1);
    memcpy(out,v,k+1);return (DWORD)k;
}
static inline BOOL WriteFile(HANDLE handle,const void *b,DWORD n,DWORD *sent,void *ignored) {
    (void)ignored;ssize_t k=write((int)(intptr_t)handle,b,n);*sent=k<0?0:(DWORD)k;return k>=0;
}
static inline BOOL CloseHandle(HANDLE h) {return close((int)(intptr_t)h)==0;}
#endif
