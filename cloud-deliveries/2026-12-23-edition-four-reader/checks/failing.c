#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
#include <errno.h>
#include <string.h>
/* the N-th request for storage fails, all others hold */
static long left=-2;
static int no(void){ if(left==-2){const char*e=getenv("FAIL_AT"); left=e?atol(e):-1;} if(left<0) return 0; if(left==0){left=-1;errno=ENOMEM;return 1;} --left; return 0; }
extern void*__libc_malloc(size_t); extern void*__libc_calloc(size_t,size_t); extern void*__libc_realloc(void*,size_t);
void*malloc(size_t n){return no()?NULL:__libc_malloc(n);}
void*calloc(size_t a,size_t b){return no()?NULL:__libc_calloc(a,b);}
void*realloc(void*p,size_t n){return no()?NULL:__libc_realloc(p,n);}
