/* The reviewer's driver. One line in: OP HEX HEX. One line out. Every array has its exact length on the heap, so the address checker sees
   the first word too far. Every scratch and destination is filled with rubbish where the contract allows it. */
#include "a4_nat.h"
#include "dot0243.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static char *ranges; static size_t used;
static const m1_nat *X,*Y; static unsigned long long seen[2]; static int watching;
void a1_bit(void *c,unsigned p,size_t i,unsigned v) { (void)c;(void)p;(void)i;(void)v; }
void a4_watch(const m1_nat *n,size_t i) {
    if (i>=n->count) { puts("READ OUTSIDE"); exit(3); }
    if (watching && i<64) seen[n==Y && X!=Y]|=1ull<<i;
}
void a4_reads(void *c,unsigned p,size_t f,size_t l,a4_sweep s) { (void)c; used+=(size_t)sprintf(ranges+used,"%u:%zu-%zu:%d,",p,f,l,(int)s); }
static void *exact(size_t n,int fill) { void *p=malloc(n); if (!p) exit(4); memset(p,fill,n); return p; }
static m1_nat get(const char *h) {
    size_t k=strlen(h),n=(k+7)/8; m1_nat z={n,exact(4*n,0)};
    for (size_t i=0;i<k;++i) { char c=h[k-1-i]; z.limbs[i/8]|=(uint32_t)(c<='9' ? c-'0' : c-'a'+10)<<(i%8*4); }
    return z;
}
static void put(const uint32_t *w,size_t n) { for (size_t i=n;i--;) printf("%08x",w[i]); putchar(' '); }
static void out(m1_nat *z) { if (z->count>1 && !z->limbs[z->count-1]) { puts("NOT CANONICAL"); exit(5); } put(z->limbs,z->count); free(z->limbs); }
static m1_nat room(size_t w) { m1_nat z={0}; if (!a1_reserve(&z,w)) exit(6); return z; }
static size_t width(const m1_nat *n) { size_t w; if (m1_nat_width(n,&w)!=NAT_OK) exit(7); return w; }
static void prices(void) { /* P OP A B ZERO GRANT */
    unsigned op,zero; size_t a,b,g; a4_quote q;
    if (scanf("%u %zu %zu %u %zu",&op,&a,&b,&zero,&g)!=5) exit(8);
    a4_quoted r=a4_price((a4_op)op,a,b,zero,g,&q);
    if (r==A4_QUOTED) printf("Q %d %zu %zu %zu %zu %zu %d %zu %zu\n",(int)q.row,q.R,q.T,q.gamma,q.w,q.c,(int)q.form,q.lo,q.hi);
    else puts(r==A4_CERTIFIED ? "C" : "L");
}
int main(void) {
    static char name[16],h[2][200000]; static const char *const names[]={"mul","divmod","shl","shr","and","or","xor"};
    ranges=malloc(4096);
    while (scanf("%15s",name)==1) {
        if (!strcmp(name,"P")) { prices(); continue; }
        if (scanf("%199999s %199999s",h[0],h[1])!=2) return 9;
        int same=name[0]=='='; char *op=name+same;
        m1_nat x=get(h[0]),y2=get(h[1]); const m1_nat *y=same ? &x : &y2;
        X=&x; Y=y; used=0; /* reset at the end of the loop */ ranges[0]=0; seen[0]=seen[1]=0;
        if (!strcmp(op,"dmul")) { size_t n=x.count+y->count; uint32_t *z=exact(4*n,0); dot_mul(z,x.limbs,x.count,y->limbs,y->count); put(z,n); free(z); }
        else if (!strcmp(op,"ddiv")) {
            uint32_t *q=exact(4*x.count,0),*r=exact(4*y->count+4,0); dot_div(q,r,x.limbs,x.count,y->limbs,y->count);
            put(q,x.count); put(r,y->count+1); free(q); free(r);
        } else if (!strcmp(op,"dword")) { uint32_t *q=exact(4*x.count,0x5a),r=dot_word(q,x.limbs,x.count,y->limbs[0]); put(q,x.count); put(&r,1); free(q); }
        else {
            int k=0; while (k<7 && strcmp(op,names[k])) ++k;
            if (k==7) return 10;
            a4_op o=(a4_op)k; a4_quote q; size_t a=width(&x),b=width(y); bool ok=true;
            if (a4_price(o,a,b,m1_nat_zero(y),1000,&q)!=A4_QUOTED) return 11;
            watching=1;
            if (o==A4_DIVMOD) {
                if (q.row==A4_ZERO_DIVISOR) printf("zero ");
                else {
                    size_t u=1,v=a; uint32_t *s=NULL;
                    if (q.row==A4_FUNDED) { s=exact(4*y->count,0xa5); nat_size_divmod(&x,y,&q,s,NULL,&u,&v); memset(s,0x3c,4*y->count); }
                    watching=0;
                    m1_nat Q=room(u),R=room(v); ok=nat_divmod(&Q,&R,&x,y,s); free(s);
                    out(&Q); out(&R); printf("%zu %zu ",u,v);
                }
            } else {
                size_t c; m1_nat z; a4_shift t={0};
                if (o==A4_MUL) c=nat_size_mul(&x,y,&q,NULL);
                else if (o==A4_SHL) { t=nat_size_shl(&x,y,&q,NULL); c=t.width; }
                else if (o==A4_SHR) { t=nat_size_shr(y,&q,NULL); c=t.width; }
                else c=nat_size_bits(o,&x,y,&q,NULL);
                watching=0; z=room(c);
                ok=o==A4_MUL ? nat_mul(&z,&x,y) : o==A4_SHL ? nat_shl(&z,&x,&t) : o==A4_SHR ? nat_shr(&z,&x,&t) : nat_bits(o,&z,&x,y);
                out(&z); printf("%zu ",c);
            }
            printf("%s %d %llx %llx ",used ? ranges : "-",ok,seen[0],seen[1]);
        }
        putchar('\n');
        X=Y=NULL; free(x.limbs); free(y2.limbs);
    }
    free(ranges);
    return 0;
}
