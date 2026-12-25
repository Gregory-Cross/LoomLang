/* the request for storage with the number FAIL_AT, counted from 1, gives nothing; with FAIL_FROM every later one too */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <stdio.h>
#include <unistd.h>
static long at=-1,n; static int on,from;
static int now(void){ if(at<0){ char*s=getenv("FAIL_AT"); at=s?atol(s):0; from=getenv("FAIL_FROM")!=0; } if(!on) return 0; ++n; return at&&(from?n>=at:n==at); }
void *malloc(size_t k){ static void*(*f)(size_t); if(!f)f=dlsym(RTLD_NEXT,"malloc"); return now()?0:f(k); }
void *realloc(void*p,size_t k){ static void*(*f)(void*,size_t); if(!f)f=dlsym(RTLD_NEXT,"realloc"); return now()?0:f(p,k); }
extern void *__libc_calloc(size_t,size_t);
void *calloc(size_t a,size_t b){ return now()?0:__libc_calloc(a,b); }
__attribute__((constructor)) static void begin(void){ on=1; }
__attribute__((destructor)) static void end(void){ char b[40]; int k=snprintf(b,40,"\nREQUESTS %ld\n",n); if(write(2,b,k)){} }
