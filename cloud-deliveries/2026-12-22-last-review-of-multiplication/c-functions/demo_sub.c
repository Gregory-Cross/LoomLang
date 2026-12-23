/* Task 3: nat_sub_floor on 5 - 2^32 with the operands' words missing. It answers 0 and true, so it read no digit of either. */
#include "a1_nat.h"
#include <stdio.h>
void a1_bit(void *c,unsigned p,size_t i,unsigned v) { (void)c; (void)p; (void)i; (void)v; }
int main(void) {
    uint32_t v=9; m1_nat x={1,NULL},y={2,NULL},z={1,&v};
    bool ok=nat_sub_floor(&z,&x,&y); printf("sub, widths 3 and 33: %d, number %u, no digit read; table E4-b: 0..2 and 0..32\n",ok,(unsigned)v); return 0;
}
