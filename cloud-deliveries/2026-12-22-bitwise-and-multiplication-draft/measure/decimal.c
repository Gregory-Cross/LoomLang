/* The time of m1_nat_decimal, twice, as a committed event needs it, beside the price of the cheapest event that makes such a number: 1 << n. */
#define _POSIX_C_SOURCE 199309L
#include "a4_nat.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
void a4_reads(void *c,unsigned p,size_t f,size_t l,a4_sweep s) { (void)c; (void)p; (void)f; (void)l; (void)s; }
void a1_bit(void *c,unsigned p,size_t i,unsigned v) { (void)c; (void)p; (void)i; (void)v; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return (double)t.tv_sec*1e9+(double)t.tv_nsec; }
int main(void) {
    puts("the result 2^(32k-1) of a shift, k words, written in decimal twice:");
    for (size_t k=1;k<=10000;k=k<3 ? k*3 : k*10/3+(k%3!=0)) {
        size_t n=32*k-1,b=1;
        while (n>>b) ++b;
        a4_quote q;
        if (a4_price(A4_SHL,1,b,false,64,&q)!=A4_QUOTED) return 1;
        m1_nat x={0};
        if (!a1_reserve(&x,n+1)) return 1;
        x.limbs[k-1]=UINT32_C(1)<<31;
        size_t loops=k<100 ? 1000 : k<1000 ? 20 : 1;
        double t=now();
        for (size_t i=0;i<2*loops;++i) { char *s; if (m1_nat_decimal(&x,&s)) return 1; free(s); }
        t=(now()-t)/(double)loops;
        printf("  k=%5zu  price %8zu units  %14.0f ns  %9.4f units per ns\n",k,q.w,t,(double)q.w/t);
        fflush(stdout);
        m1_nat_clear(&x);
    }
    return 0;
}
