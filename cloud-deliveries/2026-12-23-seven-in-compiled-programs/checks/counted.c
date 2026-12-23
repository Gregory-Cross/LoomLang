/* Counts the blocks that the program asks for and gives back, linked in with --wrap. It changes no answer and checks no access. */
#include <stdio.h>
#include <stdlib.h>
void *__real_calloc(size_t,size_t); void *__real_malloc(size_t); void *__real_realloc(void *,size_t); void __real_free(void *);
static long taken,given,most;
static void *took(void *p) { if (p && ++taken-given>most) most=taken-given; return p; }
void *__wrap_calloc(size_t n,size_t m) { return took(__real_calloc(n,m)); }
void *__wrap_malloc(size_t n) { return took(__real_malloc(n)); }
void *__wrap_realloc(void *p,size_t n) { return p?__real_realloc(p,n):took(__real_realloc(p,n)); }
void __wrap_free(void *p) { if (p) ++given; __real_free(p); }
static void tell(void) { fprintf(stderr,"COUNTED %ld %ld %ld\n",taken,given,most); }
__attribute__((constructor)) static void begin(void) { atexit(tell); }
