/* Counts what a compiled program stores, without changing it: linked with -Wl,--wrap. Prints one line at exit on standard error.
   blocks: values the runtime holds, those of the start included (its own calls live_allocated and live_freed).
   cells:  bytes from calloc, which holds the values and the fixed tables. text: bytes from malloc and realloc, the lines of the record.
   stack:  the deepest place at which something was asked for, from the first request on. "at" is the state at the first line that is written; what admission needed before it is left out. */
#include <stdio.h>
#include <stdlib.h>
#include <malloc.h>
#include <stdint.h>
#include <stddef.h>
static long blocks,most,cells,most_cells,text,most_text,blocks0=-1,cells0; static char *high,*low;
void *__real_calloc(size_t,size_t); void *__real_malloc(size_t); void *__real_realloc(void *,size_t); void __real_free(void *);
void __real_live_allocated(void); void __real_live_freed(void); void __real_live_stdout(size_t);
/* every request gets 16 bytes in front: its size and its kind */
typedef struct { size_t size; long kind; } head;
static void here(void) { char c; if (!high) high=low=&c; if (&c<low) low=&c; if (&c>high) high=&c; }
static void more(long kind,long n) { here(); if (kind) { text+=n; if (text>most_text) most_text=text; } else { cells+=n; if (cells>most_cells) most_cells=cells; } }
void *__wrap_calloc(size_t n,size_t s) { head *h=__real_calloc(1,sizeof *h+n*s); if (!h) return NULL; h->size=n*s; h->kind=0; more(0,(long)(n*s)); return h+1; }
void *__wrap_malloc(size_t s) { head *h=__real_malloc(sizeof *h+s); if (!h) return NULL; h->size=s; h->kind=1; more(1,(long)s); return h+1; }
void *__wrap_realloc(void *p,size_t s) { if (!p) return __wrap_malloc(s); head *h=(head *)p-1; size_t old=h->size; long k=h->kind; h=__real_realloc(h,sizeof *h+s); if (!h) return NULL; h->size=s; more(k,(long)s-(long)old); return h+1; }
void __wrap_free(void *p) { if (!p) return; head *h=(head *)p-1; more(h->kind,-(long)h->size); __real_free(h); }
void __wrap_live_allocated(void) { here(); if (++blocks>most) most=blocks; __real_live_allocated(); }
void __wrap_live_freed(void) { --blocks; __real_live_freed(); }
void __wrap_live_stdout(size_t n) { if (blocks0<0) { blocks0=most=blocks; cells0=most_cells=cells; most_text=text; } __real_live_stdout(n); }
__attribute__((destructor)) static void told(void)
{ fprintf(stderr,"COUNT {\"blocks_at\":%ld,\"blocks_most\":%ld,\"cells_at\":%ld,\"cells_most\":%ld,\"text_most\":%ld,\"stack_most\":%ld}\n",blocks0,most,cells0,most_cells,most_text,(long)(high-low)); }
