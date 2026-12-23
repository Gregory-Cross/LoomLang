#include "a4_nat.h"
void a4_reads(void *c,unsigned p,size_t f,size_t l,a4_sweep s){(void)c;(void)p;(void)f;(void)l;(void)s;}
void q(size_t a,size_t b,size_t *o){a4_quote k; a4_price(A4_DIVMOD,a,b,false,0,&k); o[0]=k.w;o[1]=k.gamma;o[2]=k.lo;o[3]=k.hi;}
void a1_bit(void*d,unsigned p,size_t i,unsigned v){(void)d;(void)p;(void)i;(void)v;}
