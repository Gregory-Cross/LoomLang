/* The time of one event's number work: price, size pass, destination from the runtime's own a1_reserve, emission, free. No record is written, and
   the announced digits go nowhere. In: lines "op words_x words_y amount-or-pattern". Out: op, widths, units, digits built, ns, repetitions.
   ADD and SUB are the runtime's present functions, as a comparison. Their size pass goes digit by digit. */
#define _POSIX_C_SOURCE 199309L
#include "a4_nat.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static volatile size_t sink;
void a4_reads(void *c,unsigned p,size_t f,size_t l,a4_sweep s) { (void)c; (void)p; (void)s; sink+=f^l; }
void a1_bit(void *c,unsigned p,size_t i,unsigned v) { (void)c; (void)p; (void)i; (void)v; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return (double)t.tv_sec*1e9+(double)t.tv_nsec; }
static uint64_t state=88172645463325252u;
static uint32_t draw(void) { state^=state<<13; state^=state>>7; state^=state<<17; return (uint32_t)(state>>16); }
static m1_nat make(size_t words) {
    m1_nat z={words,malloc(words*sizeof(uint32_t))};
    for (size_t i=0;i<words;++i) z.limbs[i]=draw();
    z.limbs[words-1]|=UINT32_C(1)<<31;
    return z;
}
static size_t units,built;
static void event(int op,const m1_nat *x,const m1_nat *y) {
    size_t a,b,c;
    m1_nat z={0},r={0};
    bool ok=!m1_nat_width(x,&a) && !m1_nat_width(y,&b);
    if (op>=10) {
        a1_quote q;
        ok&=a1_price(op==10,a,b,&q);
        c=op==10 ? nat_size_add(x,y,&q,NULL) : nat_size_sub(x,y,&q,NULL);
        ok&=a1_reserve(&z,c) && (op==10 ? nat_add(&z,x,y) : nat_sub_floor(&z,x,y));
        units=q.w; built=c;
    } else {
        a4_quote q;
        ok&=a4_price((a4_op)op,a,b,m1_nat_zero(y),64,&q)==A4_QUOTED;
        if (op==A4_DIVMOD) {
            size_t qw=1,rw=a;
            uint32_t *s=NULL;
            if (q.row==A4_FUNDED) { s=malloc(y->count*sizeof *s); nat_size_divmod(x,y,&q,s,NULL,&qw,&rw); }
            c=3+qw+rw;
            ok&=a1_reserve(&z,qw) && a1_reserve(&r,rw) && nat_divmod(&z,&r,x,y,s);
            free(s);
        } else if (op==A4_SHL || op==A4_SHR) {
            a4_shift s=op==A4_SHL ? nat_size_shl(x,y,&q,NULL) : nat_size_shr(y,&q,NULL);
            c=s.width;
            ok&=a1_reserve(&z,c) && (op==A4_SHL ? nat_shl(&z,x,&s) : nat_shr(&z,x,&s));
        } else {
            c=op==A4_MUL ? nat_size_mul(x,y,&q,NULL) : nat_size_bits((a4_op)op,x,y,&q,NULL);
            ok&=a1_reserve(&z,c) && (op==A4_MUL ? nat_mul(&z,x,y) : nat_bits((a4_op)op,&z,x,y));
        }
        units=q.w; built=c;
    }
    if (!ok) { fputs("a wrong answer\n",stderr); exit(1); }
    sink+=z.limbs[0];
    m1_nat_clear(&z); m1_nat_clear(&r);
}
int main(void) {
    int op;
    size_t nx,ny,amount;
    while (scanf("%d %zu %zu %zu",&op,&nx,&ny,&amount)==4) {
        /* ny=0: the second operand is the number `amount`. */
        m1_nat x=make(nx),y=ny ? make(ny) : make(2);
        if (!ny) { y.limbs[0]=(uint32_t)amount; y.limbs[1]=(uint32_t)(amount>>32); y.count=amount>>32 ? 2 : 1; }
        size_t loops=1;
        double best=0,t;
        for (;;) { /* the shortest of five runs of at least 2 ms each */
            t=now(); for (size_t i=0;i<loops;++i) event(op,&x,&y); t=now()-t;
            if (t>2e6) break;
            loops*=2;
        }
        best=t;
        for (int k=0;k<4;++k) { t=now(); for (size_t i=0;i<loops;++i) event(op,&x,&y); t=now()-t; if (t<best) best=t; }
        size_t a,b;
        if (m1_nat_width(&x,&a) || m1_nat_width(&y,&b)) return 1;
        printf("%d %zu %zu %zu %zu %.2f %zu\n",op,a,b,units,built,best/(double)loops,loops);
        fflush(stdout);
        m1_nat_clear(&x); m1_nat_clear(&y);
    }
    return 0;
}
