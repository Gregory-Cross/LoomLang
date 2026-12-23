/* The patched nat7 beside a4_nat.c of the draft: same widths and same digits, and the time of both. One argument: 0 values, 1 times, 2 a wrong call. */
#include "a4_nat.h"
#include "nat7.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
void a4_reads(void *c,unsigned p,size_t f,size_t l,a4_sweep s) { (void)c; (void)p; (void)f; (void)l; (void)s; }
static uint64_t seed=407;
static uint32_t rnd(void) { seed=seed*UINT64_C(6364136223846793005)+1442695040888963407u; return (uint32_t)(seed>>33); }
static m1_nat num(size_t w,int kind) {
    m1_nat z={0}; if (!a1_reserve(&z,w)) exit(9);
    for (size_t i=0;i<z.count;++i) { unsigned t=kind ? rnd()%4 : 3; z.limbs[i]=t==0 ? 0 : t==1 ? UINT32_MAX : t==2 ? UINT32_C(1)<<31 : rnd(); }
    unsigned s=(unsigned)((w-1)%32); uint32_t *h=z.limbs+z.count-1;
    *h=(*h&(uint32_t)((UINT64_C(2)<<s)-1))|UINT32_C(1)<<s; return z;
}
static double now(void) { return (double)clock()/CLOCKS_PER_SEC; }
static void need(bool ok,const char *what) { if (!ok) { printf("DIFFERENT OR REFUSED %s\n",what); exit(1); } }
/* which: 0 nat7, 1 a4 */
static void run(int which,int op,const m1_nat *x,size_t a,const m1_nat *y,size_t b,m1_nat out[2]) {
    m1_nat s={0}; size_t c,d; a4_quote q; a4_op o=op==0 ? A4_MUL : op==1 ? A4_DIVMOD : op==2 ? A4_AND : op==3 ? A4_OR : A4_XOR;
    if (which) need(a4_price(o,a,b,false,1,&q)==A4_QUOTED,"price");
    if (op==1) {
        need(a1_reserve(&s,which ? 32*y->count : b+1),"room");
        if (which) nat_size_divmod(x,y,&q,s.limbs,NULL,&c,&d); else need(n7_size_divmod(&c,&d,&s,x,a,y,b),"size");
        need(a1_reserve(out,c) && a1_reserve(out+1,d),"room");
        need(which ? nat_divmod(A4_FUNDED,out,out+1,x,y,s.limbs,NULL) : n7_divmod(out,c,out+1,d,&s,x,a,y,b),"divmod");
        m1_nat_clear(&s); return;
    }
    if (op==0) c=which ? nat_size_mul(x,y,&q,NULL) : n7_size_mul(x,a,y,b);
    else c=which ? nat_size_bits(o,x,y,&q,NULL) : n7_size_bits((n7_logic)(op-2),x,a,y,b);
    need(a1_reserve(out,c),"room");
    if (op==0) need(which ? nat_mul(out,x,y,NULL) : n7_mul(out,c,x,a,y,b),"mul");
    else need(which ? nat_bits(o,out,x,y,c,NULL) : n7_bits((n7_logic)(op-2),out,c,x,a,y,b),"bits");
}
int main(int argc,char **argv) {
    const char *name[]={"mul","divmod","and","or","xor"};
    if (argc>1 && atoi(argv[1])==2) { /* a shift that does not belong to x = 5: width 1, amount 0 */
        m1_nat x={0},z={0},w={0}; if (m1_nat_parse(&x,"5") || !a1_reserve(&z,1) || !a1_reserve(&w,1)) return 9;
        a4_shift s={1,0,false}; n7_shift t={1,0,false}; bool old=nat_shl(&z,&x,&s,NULL),new=n7_shl(&w,&t,&x,3);
        printf("wrong shift told: a4 nat_shl %s, n7_shl %s\n",old ? "true" : "false",new ? "true" : "false");
        m1_nat_clear(&x); m1_nat_clear(&z); m1_nat_clear(&w); return 0;
    }
    if (argc>1 && atoi(argv[1])) {
        for (size_t w=1024;w<=4096;w*=4) for (int op=0;op<5;++op) {
            size_t a=op==0 ? w : 2*w; double t[2]; m1_nat x=num(a,0),y=num(w,0);
            for (int k=0;k<2;++k) { double s=now(); int n=0; do { m1_nat z[2]={{0},{0}}; run(k,op,&x,a,&y,w,z); m1_nat_clear(z); m1_nat_clear(z+1); ++n; } while (now()-s<0.3); t[k]=(now()-s)*1e6/n; }
            printf("%-6s widths %zu, %zu: digit by digit %.1f us, by words %.2f us\n",name[op],a,w,t[0],t[1]); m1_nat_clear(&x); m1_nat_clear(&y); }
        return 0;
    }
    unsigned long n=0;
    for (int i=0;i<4000;++i) {
        size_t a=1+rnd()%300,b=1+rnd()%(i%2 ? 300 : 70); m1_nat x=num(a,1),y=num(b,1);
        for (int op=0;op<5;++op) { if (op==1 && a<b) continue;
            m1_nat z[2][2]={{{0},{0}},{{0},{0}}}; run(0,op,&x,a,&y,b,z[0]); run(1,op,&x,a,&y,b,z[1]);
            for (int k=0;k<(op==1 ? 2 : 1);++k) need(z[0][k].count==z[1][k].count && !memcmp(z[0][k].limbs,z[1][k].limbs,4*z[0][k].count),name[op]);
            for (int k=0;k<4;++k) m1_nat_clear(&z[k/2][k%2]);
            ++n; }
        m1_nat_clear(&x); m1_nat_clear(&y);
    }
    printf("compared %lu, all the same\n",n); return 0;
}
