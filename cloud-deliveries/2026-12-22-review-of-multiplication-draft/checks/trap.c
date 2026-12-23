/* nat_divmod(..., NULL) for a row with a >= b: 5 by 2. A true answer would be 2 and 1, or `false`. */
#include "a4_nat.h"
#include <stdio.h>
void a1_bit(void *c,unsigned p,size_t i,unsigned v){(void)c;(void)p;(void)i;(void)v;}
void a4_reads(void *c,unsigned p,size_t f,size_t l,a4_sweep s){(void)c;(void)p;(void)f;(void)l;(void)s;}
int main(void){ uint32_t x[]={5},y[]={2},q[]={0},r[]={0}; m1_nat X={1,x},Y={1,y},Q={1,q},R={1,r};
  bool ok=nat_divmod(&Q,&R,&X,&Y,NULL);
  printf("5 by 2 without scratch: %s, quotient %u, remainder %u\n",ok ? "true" : "false",q[0],r[0]); return 0; }
