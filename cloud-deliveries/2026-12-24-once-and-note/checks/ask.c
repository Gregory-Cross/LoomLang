/* ASK_N the request that is refused, ASK_ALL each later one too; ASK_W the write that fails, ASK_HOW: "none" nothing is written, "half", "one", "less" a
   part of it, "kill" half of it and then SIGKILL; ASK_K the bytes that the output takes in all; ASK_L the longest record. ASK_TELL a descriptor for
   the account: requests, each request's asker if ASK_LIST, what was not given back, the most bytes held at once. */
#define _GNU_SOURCE 1
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <malloc.h>
#include <errno.h>
static long asked,n_,all_,w_,k_=-1,l_,writes,sent,held,most,tell_=-1,list_,left; static const char *how="",*who="-"; static char *log_; static size_t used,room;
static long num(const char *n,long d){const char *v=getenv(n);return v?atol(v):d;}
static void note(const char *a,long b){ if(!list_) return; if(used+200>room){room=room?2*room:1<<16;log_=realloc(log_,room);} used+=sprintf(log_+used,"%s %ld\n",a,b); }
static void told(void){ if(tell_<0) return; char b[300]; int k=sprintf(b,"requests %ld refused %s left %ld most %ld writes %ld\n",asked,who,left,most,writes); if(used) (void)!write(tell_,log_,used); (void)!write(tell_,b,k); }
__attribute__((constructor)) static void begin(void){ n_=num("ASK_N",0);all_=num("ASK_ALL",0);w_=num("ASK_W",0);k_=num("ASK_K",-1);l_=num("ASK_L",4000000);tell_=num("ASK_TELL",-1);list_=num("ASK_LIST",0);if(getenv("ASK_HOW"))how=getenv("ASK_HOW");atexit(told); }
static int no(const char *f){ ++asked; note(f,sent); if(!n_||(all_?asked<n_:asked!=n_)) return 0; if(*who=='-') who=f; return 1; }
static void *in(void *p){ if(!p) abort(); ++left; held+=malloc_usable_size(p); if(held>most) most=held; return p; }
void ask_free(void *p){ if(p){--left; held-=malloc_usable_size(p);} free(p); }
void *ask_malloc(size_t n,const char *f){ return no(f)?NULL:in(malloc(n?n:1)); }
void *ask_calloc(size_t k,size_t n,const char *f){ if(no(f)) return NULL; if(n&&k>(size_t)-1/n) return NULL; return in(calloc(k?k:1,n?n:1)); }
void *ask_realloc(void *p,size_t n,const char *f){ if(no(f)) return NULL; if(p){--left;held-=malloc_usable_size(p);} return in(realloc(p,n)); }
size_t ask_record_bytes(void){ return (size_t)l_; }
long ask_write(int f,const void *b,size_t n){
    if(f!=1) return write(f,b,n);
    ++writes; note("WRITE",(long)n); size_t m=n;
    if(writes==w_){ if(!strcmp(how,"none")){errno=ENOSPC;return -1;} m=!strcmp(how,"half")||!strcmp(how,"kill")?n/2:!strcmp(how,"one")?1:n-1; }
    if(k_>=0 && sent+(long)m>k_) m=k_-sent;
    if(k_>=0 && !m && n){errno=ENOSPC;return -1;}
    long r=write(f,b,m); if(r>0) sent+=r;
    if(writes==w_&&!strcmp(how,"kill")) raise(SIGKILL);
    return r;
}
