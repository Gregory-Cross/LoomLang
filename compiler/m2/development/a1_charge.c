/* Direct charge adapter. An unfunded quote does not even parse the payload. */
#include "a1_nat.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void a1_bit(void *p,unsigned pos,size_t i,unsigned bit) {
    (void)pos; (void)i; (void)bit; ++*(size_t *)p;
}
int main(int argc,char **argv) {
    if (argc!=7) return 2;
    bool add=!strcmp(argv[1],"Add");
    if (!add && strcmp(argv[1],"Sub")) return 2;
    size_t a=strtoull(argv[2],NULL,10),b=strtoull(argv[3],NULL,10);
    size_t work=strtoull(argv[4],NULL,10),width=0,reads=0;
    a1_quote q;
    if (!a1_price(add,a,b,&q)) return 2;
    if (work>=q.w) {
        m1_nat x={0},y={0};
        size_t u,v;
        if (m1_nat_parse(&x,argv[5])!=NAT_OK || m1_nat_parse(&y,argv[6])!=NAT_OK ||
            m1_nat_width(&x,&u)!=NAT_OK || m1_nat_width(&y,&v)!=NAT_OK || u!=a || v!=b) return 2;
        width=(add?nat_size_add:nat_size_sub)(&x,&y,&q,&reads);
        m1_nat_clear(&x); m1_nat_clear(&y);
    }
    printf("%zu %zu %zu %d %zu %zu\n",q.w,q.lo,q.hi,(int)q.interval,width,reads);
    return 0;
}
