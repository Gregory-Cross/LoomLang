/* The old and the new spelling of a text (string and append of the two runtimes): every text of up to two bytes, then random ones, with a limit and with a refused growth. */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define LOOM_A2 1
#define LOOM_A3 1
static long left_=-1; static void *grow(void *p,size_t n){ if(left_>=0 && !left_--) return NULL; return realloc(p,n); }
#define realloc grow
typedef struct { char *data; size_t length,capacity; bool failed; size_t limit; bool over; } line;
#define append old_append
#define put old_put
#define string old_string
#include "old.inc"
#undef append
#undef put
#undef string
#include "new.inc"
static unsigned long long s_=88172645463325252ull; static unsigned r_(void){ s_^=s_<<13; s_^=s_>>7; s_^=s_<<17; return (unsigned)(s_>>11); }
static long tried,escaped,overs,fails;
static void one(const char *t,size_t before,size_t limit,long refuse){
    line a={0},b={0}; a.limit=b.limit=limit; static char pad[5000]; memset(pad,'x',sizeof pad);
    left_=refuse; old_append(&a,pad,before); old_string(&a,t); left_=refuse; append(&b,pad,before); string(&b,t); ++tried; overs+=a.over; fails+=a.failed; left_=-1;
    /* of a failed line only the marks are used, and a growth can come before or after the limit */
    if (a.failed!=b.failed || (refuse<0 && a.over!=b.over) || (!a.failed && (a.length!=b.length || a.capacity!=b.capacity || memcmp(a.data,b.data,a.length)))) { printf("DIFFERENT at a text of %zu bytes, first %d\n",strlen(t),t[0]); exit(1); }
    escaped+=!a.failed && a.length!=before+strlen(t)+2; (free)(a.data); (free)(b.data);
}
int main(void){
    char t[700]; t[2]=0; one("",0,0,-1);
    for (int i=1;i<256;++i) { t[0]=(char)i; t[1]=0; one(t,0,0,-1); for (int j=1;j<256;++j) { t[1]=(char)j; one(t,0,0,-1); } }
    for (int k=0;k<200000;++k) { size_t n=r_()%(k%5?40:600); for (size_t i=0;i<n;++i) { unsigned c=r_(); t[i]=(char)(c%7?32+c%95:1+c%255); } t[n]=0; size_t before=r_()%600; one(t,before,k%3?0:1+before+r_()%700,k%4==3?r_()%5:-1); }
    printf("texts %ld, with an escape %ld, over the limit %ld, failed %ld: all alike\n",tried,escaped,overs,fails); return 0;
}
