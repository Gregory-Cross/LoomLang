/* LD_PRELOAD: peak of live heap bytes: requested, and chunk bytes (malloc_usable_size+8, glibc's header). Written to fd HEAP_FD at exit. */
#define _GNU_SOURCE
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <malloc.h>
#include <unistd.h>
extern void *__libc_malloc(size_t),*__libc_calloc(size_t,size_t),*__libc_realloc(void*,size_t); extern void __libc_free(void*);
static size_t now,peak,big; static unsigned long calls,frees;
static void in(void *p,size_t ask){ if(p){now+=malloc_usable_size(p)+8; if(now>peak)peak=now; ++calls; if(ask>big)big=ask;} }
void *malloc(size_t n){void*p=__libc_malloc(n);in(p,n);return p;}
void *calloc(size_t a,size_t b){void*p=__libc_calloc(a,b);in(p,a*b);return p;}
void *realloc(void*q,size_t n){ size_t old=q?malloc_usable_size(q)+8:0; void*p=__libc_realloc(q,n); if(p){now-=old; if(old)++frees; in(p,n);} return p;}
void free(void*p){ if(p){now-=malloc_usable_size(p)+8;++frees;__libc_free(p);} }
__attribute__((destructor)) static void end(void){ const char*s=getenv("HEAP_FD"); if(s) dprintf(atoi(s),"%zu %zu %zu %lu %lu\n",peak,now,big,calls,frees); }
