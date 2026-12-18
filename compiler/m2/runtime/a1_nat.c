#include "a1_nat.h"
#include <stdlib.h>
#include <string.h>

/* In the framed edition 8 million decimal bytes and the sum of one
   extra bit per written addition fit far below this checked envelope. */
bool a1_price(bool add, size_t a, size_t b, a1_quote *q) {
    size_t m = a > b ? a : b;
    if (!a || !b || m > (SIZE_MAX-4*sizeof(size_t)*8-8)/6) return false;
    size_t p=0;
    for (size_t t=2*(a+b+2); t; t>>=1) ++p;
    size_t r=add ? m+1 : a;
#ifdef A1_PLANT_A4
    if (add) --r;
#endif
    *q=(a1_quote){a,b,m,p,r,4*p,a+b+r+2*(m+1)+4*p,1,1,false};
    if (add) {
        q->lo=(a==b && a>1) ? m+1 : m;
        q->hi=m+1;
    } else if (a>b && a-b>1) {
        q->lo=a-1; q->hi=a;
    } else {
        q->interval=true;
        if (a==b && a>1) q->hi=a-1;
        if (a>b) q->hi=a;
    }
    return true;
}
bool a1_space(size_t bits, size_t *count) {
    if (!bits) return false;
    *count=(bits-1)/32+1;
    return *count <= (size_t)PTRDIFF_MAX/sizeof(uint32_t);
}
bool a1_reserve(m1_nat *z, size_t bits) {
    size_t n;
    if (z->limbs || !a1_space(bits,&n)) return false;
    uint32_t *p=calloc(n,sizeof *p);
    if (!p) return false;
    *z=(m1_nat){n,p};
    return true;
}
int nat_compare(const m1_nat *x, const m1_nat *y) {
    if (x->count!=y->count) return x->count>y->count ? 1 : -1;
    for (size_t i=x->count;i--;) {
        if (x->limbs[i]!=y->limbs[i]) return x->limbs[i]>y->limbs[i] ? 1 : -1;
    }
    return 0;
}
static unsigned bit(const m1_nat *n,size_t i,unsigned pos,void *ctx) {
    unsigned v=(n->limbs[i/32]>>(i%32))&1u;
    a1_bit(ctx,pos,i,v);
    return v;
}
static size_t scan(bool add,const m1_nat *x,const m1_nat *y,const a1_quote *q,
                   void *ctx) {
    size_t width=1;
    unsigned carry=0;
    for (size_t i=0;i<q->m;++i) {
        unsigned a=i<q->a ? bit(x,i,1,ctx) : 0;
        unsigned b=i<q->b ? bit(y,i,2,ctx) : 0;
#ifdef A1_PLANT_A17_PAD
        if (i>=q->b) a1_bit(ctx,2,i,0);
#endif
        if ((a^b^carry)&1u) width=i+1;
        carry=add ? (a+b+carry)>>1 : (unsigned)(a<b+carry);
    }
    return add ? q->m+carry : (carry ? 1 : width);
}
size_t nat_size_add(const m1_nat *x,const m1_nat *y,const a1_quote *q,void *ctx) {
    return scan(true,x,y,q,ctx);
}
size_t nat_size_sub(const m1_nat *x,const m1_nat *y,const a1_quote *q,void *ctx) {
    return scan(false,x,y,q,ctx);
}
static uint64_t limb(const m1_nat *x,size_t i) {
    return i<x->count ? x->limbs[i] : 0;
}
bool nat_add(m1_nat *z,const m1_nat *x,const m1_nat *y) {
    if (!z->count || z->count<x->count || z->count<y->count) return false;
    uint64_t carry=0;
    for (size_t i=0;i<z->count;++i) {
        uint64_t v=limb(x,i)+limb(y,i)+carry;
        z->limbs[i]=(uint32_t)v;
        carry=v>>32;
#ifdef A1_PLANT_A1
        carry=0;
#endif
    }
    while (z->count>1 && !z->limbs[z->count-1]) --z->count;
    return !carry;
}
bool nat_sub_floor(m1_nat *z,const m1_nat *x,const m1_nat *y) {
    if (!z->count) return false;
    if (nat_compare(x,y)<=0) {
        z->count=1; z->limbs[0]=0;
#ifdef A1_PLANT_A3
        z->limbs[0]=x->limbs[0]-y->limbs[0];
#endif
        return true;
    }
    uint64_t borrow=0;
    for (size_t i=0;i<x->count;++i) {
        uint64_t a=limb(x,i), b=limb(y,i)+borrow;
#ifdef A1_PLANT_A2
        /* Lose the incoming borrow in an intermediate zero limb. */
        if (i && !a && !limb(y,i) && borrow) b=0;
#endif
        uint32_t v=(uint32_t)(a-b);
        if (i<z->count) z->limbs[i]=v;
        else if (v) return false;
        borrow=a<limb(y,i)+borrow;
    }
    while (z->count>1 && !z->limbs[z->count-1]) --z->count;
    return !borrow;
}
