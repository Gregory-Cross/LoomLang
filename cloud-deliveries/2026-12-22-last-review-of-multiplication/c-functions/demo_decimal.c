/* Remark on m1_nat_decimal: seconds for 2^n, one line for each n. */
#include "a4_nat.h"
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
void a4_reads(void *c,unsigned p,size_t f,size_t l,a4_sweep s) { (void)c; (void)p; (void)f; (void)l; (void)s; }
static double now(void) { return (double)clock()/CLOCKS_PER_SEC; }
int main(void) {
    for (uint32_t n=1u<<14;n<=1u<<19;n*=2) {
        uint32_t one=1,am=n; m1_nat x={1,&one},y={1,&am},z={0};
        a4_quote q; size_t b; if (m1_nat_width(&y,&b)) return 1;
        if (a4_price(A4_SHL,1,b,false,64,&q)!=A4_QUOTED) return 1;
        double t0=now(); a4_shift h=nat_size_shl(&x,&y,&q,NULL); z=(m1_nat){(h.width-1)/32+1,calloc((h.width-1)/32+1,4)};
        if (!nat_shl(&z,&x,&h,NULL)) return 1;
        double t1=now(); char *s; if (m1_nat_decimal(&z,&s)) return 1; double t2=now();
        printf("1 shl %7u: w=%8zu c=%7zu, shift %.6f s, decimal %.3f s\n",(unsigned)n,q.w,h.width,t1-t0,t2-t1); free(s); m1_nat_clear(&z);
    }
    return 0;
}
