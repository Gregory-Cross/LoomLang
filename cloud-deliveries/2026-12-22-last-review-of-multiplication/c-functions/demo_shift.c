/* Finding 1: a shift description that is not that of x. SHOW=0: a wrong number with true. SHOW=1: a read outside x (address checker). */
#include "a4_nat.h"
#include <stdio.h>
#include <stdlib.h>
void a4_reads(void *c,unsigned p,size_t f,size_t l,a4_sweep s) { (void)c; (void)s; printf("  range %u %zu..%zu\n",p,f,l); }
int main(void) {
    uint32_t *d=malloc(8); d[0]=9; d[1]=1; m1_nat x={2,d}; uint32_t v=0; m1_nat z={1,&v};
    a4_shift h={4,0,false};
    bool ok=nat_shl(&z,&x,&h,NULL); printf("shl 2^32+9 by 0, width said 4: %d, number %u\n",ok,(unsigned)v);
    v=0; ok=nat_shr(&z,&x,&h,NULL); printf("shr 2^32+9 by 0, width said 4: %d, number %u\n",ok,(unsigned)v);
#if SHOW
    h=(a4_shift){1,64,false}; v=0; ok=nat_shr(&z,&x,&h,NULL); printf("shr by 64: %d\n",ok);
#endif
    free(d); return 0;
}
