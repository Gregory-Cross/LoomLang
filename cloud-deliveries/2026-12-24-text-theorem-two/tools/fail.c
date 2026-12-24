#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdlib.h>
/* the FAIL_AT-th call of calloc, malloc or realloc made by the program gives NULL */
static long n; static int me(void){ static long at=-1; if(at<0){const char*e=getenv("FAIL_AT"); at=e?atol(e):0;} return ++n==at; }
void *__libc_malloc(size_t); void *__libc_calloc(size_t,size_t); void *__libc_realloc(void*,size_t);
void *calloc(size_t a,size_t b){ return me()?NULL:__libc_calloc(a,b); }
void *malloc(size_t a){ return me()?NULL:__libc_malloc(a); }
void *realloc(void*p,size_t a){ return me()?NULL:__libc_realloc(p,a); }
