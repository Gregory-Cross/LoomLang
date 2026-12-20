#include "a1_nat.h"
#include <stdio.h>
#include <stdlib.h>
typedef struct { const m1_nat *x,*y; size_t a,b,n; bool bad; } trace;
void a1_bit(void *ctx,unsigned pos,size_t i,unsigned value) {
    trace *t=ctx;
    size_t expected=(i<t->a?i:t->a)+(i<t->b?i:t->b)+(pos==2 && i<t->a);
    if (t->n!=expected || value>1 || (pos!=1 && pos!=2) || i>=(pos==1?t->a:t->b)) t->bad=true;
    else {
        const m1_nat *operand=pos==1?t->x:t->y;
        uint32_t place=UINT32_C(1) << (i%32);
        if (value!=(operand->limbs[i/32]/place)%2u) t->bad=true;
    }
    ++t->n;
}
static bool calculate(const m1_nat *x,const m1_nat *y,bool add) {
    size_t a,b;
    if (m1_nat_width(x,&a)!=NAT_OK || m1_nat_width(y,&b)!=NAT_OK) return false;
    a1_quote q;
    if (!a1_price(add,a,b,&q)) return false;
    trace t={x,y,a,b,0,false};
    size_t width=(add?nat_size_add:nat_size_sub)(x,y,&q,&t);
    if (t.bad || t.n!=a+b) return false;
    m1_nat z={0}; char *s=NULL;
    bool ok=a1_reserve(&z,width) && (add?nat_add:nat_sub_floor)(&z,x,y)
        && m1_nat_decimal(&z,&s)==NAT_OK;
    if (ok) printf("%zu %s %zu %zu %zu %zu %d\n",width,s,q.w,q.R,q.lo,q.hi,(int)q.interval);
    free(s); m1_nat_clear(&z);
    return ok;
}
int main(void) {
    char left[160],right[160]; int n; size_t count=0;
    while ((n=scanf("%159s%159s",left,right))==2) {
        if (++count>120000) return 3;
        m1_nat x={0},y={0};
        bool ok=m1_nat_parse(&x,left)==NAT_OK && m1_nat_parse(&y,right)==NAT_OK
            && calculate(&x,&y,true) && calculate(&x,&y,false);
        m1_nat_clear(&x); m1_nat_clear(&y);
        if (!ok) return 2;
    }
    return n==EOF && count && !ferror(stdin) && !fflush(stdout) ? 0 : 1;
}
