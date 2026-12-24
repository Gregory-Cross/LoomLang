/* trace.so: every request for storage of the child, in order, into one digest. Written to the file TRACE at the end. */
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <string.h>
extern void *__libc_malloc(size_t); extern void *__libc_calloc(size_t,size_t); extern void *__libc_realloc(void *,size_t); extern void __libc_free(void *);
static unsigned long n,bytes,frees,h=14695981039346656037ul;
static void note(size_t k,size_t s) { ++n; bytes+=s; h=(h^(k*1000003+s))*1099511628211ul; }
void *malloc(size_t s) { note(1,s); return __libc_malloc(s); }
void *calloc(size_t c,size_t s) { note(2,c*s); return __libc_calloc(c,s); }
void *realloc(void *p,size_t s) { note(3,s); return __libc_realloc(p,s); }
void free(void *p) { if (p) ++frees; __libc_free(p); }
__attribute__((destructor)) static void end(void) { char b[200]; const char *f=getenv("TRACE"); if (!f) return; int k=snprintf(b,sizeof b,"%lu %lu %lu %lx",n,bytes,frees,h); int d=open(f,O_WRONLY|O_CREAT|O_TRUNC,0600); if (d>=0) { if (write(d,b,k)<0) {} close(d); } }
