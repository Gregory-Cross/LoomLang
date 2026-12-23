#pragma once
#include <unistd.h>
#include <fcntl.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#ifndef F_GETFL
#error fcntl
#endif
typedef void *HANDLE; typedef uint32_t DWORD; typedef int BOOL; typedef void *LPVOID;
#define TRUE 1
#define FALSE 0
#define INVALID_HANDLE_VALUE ((HANDLE)(intptr_t)-1)
#define PIPE_NOWAIT 1
static inline BOOL WriteFile(HANDLE h,const void *p,DWORD n,DWORD *sent,void *o){(void)o; ssize_t k=write((int)(intptr_t)h,p,n); *sent=k<0?0:(DWORD)k; return k>=0;}
static inline DWORD GetEnvironmentVariableA(const char *n,char *b,DWORD c){const char *v=getenv(n); if(!v)return 0; size_t k=strlen(v); if(k>=c)return (DWORD)k+1; memcpy(b,v,k+1); return (DWORD)k;}
static inline BOOL SetNamedPipeHandleState(HANDLE h,DWORD *m,void *a,void *b){(void)m;(void)a;(void)b; int f=fcntl((int)(intptr_t)h,F_GETFL); return f>=0 && fcntl((int)(intptr_t)h,F_SETFL,f|O_NONBLOCK)>=0;}
static inline BOOL CloseHandle(HANDLE h){return !close((int)(intptr_t)h);}
