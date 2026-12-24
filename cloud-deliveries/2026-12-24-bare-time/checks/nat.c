/* The width pass and the comparison, old text against new, on the same numbers. Compiled twice: with OLD the runtime's old files (by digit), without it the
   new ones (by word). Both print one line for each pair, and the lines must be equal. argv: how many, seed */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "m1_nat.c"
void a4_reads_seen(unsigned,size_t,size_t);
#include "a1_nat.c"
#ifdef LOOM_A4
#include "a4_nat.c"
typedef struct { size_t first[3],last[3]; } seen;
void a4_reads(void *c,unsigned k,size_t f,size_t l,a4_sweep s) { seen *p=c; (void)s; if (p->first[k]==SIZE_MAX) p->first[k]=f; p->last[k]=l; }
#else
typedef struct { size_t first[3],last[3]; } seen;
#endif
void a1_bit(void *c,unsigned k,size_t i,unsigned v) { seen *p=c; (void)v; if (p->first[k]==SIZE_MAX) p->first[k]=i; p->last[k]=i; }
static uint64_t state;
static uint32_t rnd(void) { state^=state<<13; state^=state>>7; state^=state<<17; return (uint32_t)(state>>16); }
static void make(m1_nat *n) {
    size_t count=1+rnd()%4; n->count=count; n->limbs=calloc(count,4);
    unsigned kind=rnd()%4;
    for (size_t i=0;i<count;++i) n->limbs[i]=kind==0?UINT32_MAX:kind==1?0:kind==2?rnd():rnd()%3;
    if (rnd()%2) n->limbs[count-1]>>=rnd()%32; else n->limbs[count-1]=UINT32_C(1)<<rnd()%32;
    while (n->count>1 && !n->limbs[n->count-1]) --n->count;
}
int main(int argc,char **v) {
    long many=atol(v[1]); state=88172645463325252ull+strtoull(v[2],0,10); (void)argc;
    while (many--) {
        m1_nat x,y; make(&x); make(&y); if (rnd()%4==0) { free(y.limbs); m1_nat_copy(&y,&x); if (rnd()%2) y.limbs[rnd()%y.count]^=UINT32_C(1)<<rnd()%32; while (y.count>1 && !y.limbs[y.count-1]) --y.count; }
        size_t a,b; m1_nat_width(&x,&a); m1_nat_width(&y,&b);
        for (int add=0;add<2;++add) {
            a1_quote q; seen s; memset(&s,255,sizeof s); a1_price(add,a,b,&q); size_t w=(add?nat_size_add:nat_size_sub)(&x,&y,&q,&s);
            printf("%d %zu %zu %zu",add,a,b,w);
#ifdef LOOM_A4
            printf(" %zu %zu %zu %zu",s.first[1],s.last[1],s.first[2],s.last[2]);
#endif
            printf("\n");
        }
        m1_nat_clear(&x); m1_nat_clear(&y);
    }
}
