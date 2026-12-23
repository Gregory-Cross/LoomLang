#include "nat7.h"
#include <stdlib.h>
#include <stdint.h>
uint64_t grid_steps;
/* Every positive width maps to a nonzero limb count without rounding overflow. */
static bool room(m1_nat *z,size_t w) {
    if (!w) return false;
    size_t n=(w-1)/32+1;
    if (n>(size_t)PTRDIFF_MAX/sizeof(uint32_t)) return false;
    uint32_t *p=calloc(n,sizeof *p);
    if (!p) return false;
    *z=(m1_nat){n,p};return true;
}
static bool widths(const m1_nat*x,const m1_nat*y,size_t*a,size_t*b) {
    return m1_nat_width(x,a)==NAT_OK && m1_nat_width(y,b)==NAT_OK;
}
/* i is checked against width; padding returns zero without limb access. */
static unsigned get(const m1_nat*x,size_t i,size_t w) {
    return i<w ? (x->limbs[i/32]>>(i%32))&1u : 0u;
}
/* Caller proves i < reserved width; shift is always 0..31. */
static void set(m1_nat*x,size_t i,unsigned v) {
    uint32_t m=UINT32_C(1)<<(i%32);
    if(v) x->limbs[i/32]|=m; else x->limbs[i/32]&=~m;
}
static bool ready(m1_nat*z,const m1_nat*x,const m1_nat*y) {
    return z!=x && z!=y && !z->limbs && !z->count;
}
/* Column k contains exactly a,b in-range digit products; sum+carry <=2*min(a,b). */
static size_t product(const m1_nat*x,const m1_nat*y,size_t a,size_t b,m1_nat*z,size_t allocated) {
    size_t carry=0,w=1;
    for(size_t k=0;k<a+b;k++) { ++grid_steps;
        size_t sum=carry,lo=k>=b?k-b+1:0,hi=k<a?k:a-1;
        if(lo<=hi) for(size_t i=lo;;i++) { ++grid_steps;
            sum+=get(x,i,a)*get(y,k-i,b); /* lo<=i<=hi ensures k-i<b */
            if(i==hi) break;
        }
        unsigned v=(unsigned)(sum&1u);carry=sum>>1;
        if(v) w=k+1;
        if(z && k<allocated) set(z,k,v);
    }
    return w;
}
bool n7_mul(m1_nat*z,const m1_nat*x,const m1_nat*y) {
    size_t a,b;if(!ready(z,x,y)||!widths(x,y,&a,&b)||a>SIZE_MAX-b) return false;
    /* a+b representable ensures twice min(a,b), all column indices and sums fit. */
    size_t w=product(x,y,a,b,NULL,0);m1_nat tmp={0};
    if(!room(&tmp,w)) return false;
    (void)product(x,y,a,b,&tmp,w);*z=tmp;return true;
}
static unsigned logic(unsigned k,unsigned a,unsigned b) {return k==0?a&b:k==1?a|b:a^b;}
static bool boolean(m1_nat*z,const m1_nat*x,const m1_nat*y,unsigned k) {
    size_t a,b;if(!ready(z,x,y)||!widths(x,y,&a,&b))return false;
    size_t w=k==0?(a<b?a:b):(a>b?a:b);
    /* Descending size scan visits [0,w); canonical zero width1. */
    for(;;) { ++grid_steps;
        unsigned d=logic(k,get(x,w-1,a),get(y,w-1,b));
        if(d || w==1) break;
        --w;
    }
    m1_nat tmp={0};if(!room(&tmp,w))return false;
    for(size_t i=0;i<w;i++){++grid_steps;set(&tmp,i,logic(k,get(x,i,a),get(y,i,b)));}
    *z=tmp;return true;
}
bool n7_and(m1_nat*z,const m1_nat*x,const m1_nat*y){return boolean(z,x,y,0);}
bool n7_or(m1_nat*z,const m1_nat*x,const m1_nat*y){return boolean(z,x,y,1);}
bool n7_xor(m1_nat*z,const m1_nat*x,const m1_nat*y){return boolean(z,x,y,2);}
/* Build size_t shift amount only when representable, one bit at a time. */
static bool amount(const m1_nat*y,size_t b,size_t*out) {
    size_t v=0;
    /* Remainder <d<2^b: scan b slots, only write below allocated rw. */
    for(size_t i=b;i--;) { ++grid_steps;
        unsigned d=get(y,i,b);
        if(v>(SIZE_MAX-d)/2)return false;
        v=2*v+d;
    }
    *out=v;return true;
}
static bool shift(m1_nat*z,const m1_nat*x,const m1_nat*y,bool left) {
    size_t a,b,n=0;if(!ready(z,x,y)||!widths(x,y,&a,&b))return false;
    size_t aw=0;for(size_t t=a;t;t>>=1)++aw;
    /* b>bits(a) gives y>=2^(b-1)>a, so no operand digits read for far SHR. */
    bool far=!left && b>aw;
    bool fits=!far && amount(y,b,&n);bool zero=!far && m1_nat_zero(x);
    if(left&&!zero&&(!fits||n>SIZE_MAX-a))return false;
    size_t w=zero?1:left?a+n:(!fits||n>=a?1:a-n);
    m1_nat tmp={0};if(!room(&tmp,w))return false;
    /* Left i>=n gives in-range i-n; right i<w=a-n implies i+n<a. */
    if(!zero)for(size_t i=0;i<w;i++) { ++grid_steps;
        unsigned d=left?(i>=n?get(x,i-n,a):0u):fits&&n<a?get(x,i+n,a):0u;
        set(&tmp,i,d);
    }
    *z=tmp;return true;
}
bool n7_shl(m1_nat*z,const m1_nat*x,const m1_nat*y){return shift(z,x,y,true);}
bool n7_shr(m1_nat*z,const m1_nat*x,const m1_nat*y){return shift(z,x,y,false);}
/* A pass follows 0293, B=b+1, K=a-b+1; B,K representable checked by caller. */
static void pass(const m1_nat*x,const m1_nat*y,size_t a,size_t b,m1_nat*s,
                 m1_nat*q,m1_nat*r,size_t*qw,size_t*rw) {
    /* a>=b>=1 and b<SIZE_MAX imply B,K fit and K<=a. */
    size_t B=b+1,K=a-b+1;
    for(size_t i=B;i--;){++grid_steps;set(s,i,i<b-1?get(x,i+K,a):0);} /* i+K<=a-1 */
    size_t qwidth=1,rwidth=1;
    /* k<K<=a; descending shift reads i-1 before that slot is overwritten. */
    for(size_t k=K;k--;) { ++grid_steps;
        for(size_t i=B;i--;){++grid_steps;set(s,i,i?get(s,i-1,B):get(x,k,a));}
        /* Comparison i<B, divisor get pads at i=b; buffer is fully initialized. */
        int rel=0;
        for(size_t i=B;i--;) { ++grid_steps;
            unsigned u=get(s,i,B),v=get(y,i,b);
            if(!rel && u!=v) rel=u>v?1:-1;
        }
        unsigned take=rel>=0;
        if(take) {
            /* Ascending subtraction i<B, u<=1,v<=2; no leftover borrow by comparison. */
            unsigned borrow=0;
            for(size_t i=0;i<B;i++) { ++grid_steps;
                unsigned u=get(s,i,B),v=get(y,i,b)+borrow;
                set(s,i,(u+2u-v)&1u);borrow=u<v;
            }
            /* k<K, hence k+1<=K and no addition overflow. */
            if(k+1>qwidth)qwidth=k+1;
        }
        /* q has exact qw reserved slots; only write positions below qw. */
        if(q && k<*qw)set(q,k,take);
    }
    /* Remainder <d<2^b: scan b slots, only write below allocated rw. */
    for(size_t i=b;i--;) { ++grid_steps;
        unsigned d=get(s,i,B);
        if(d && i+1>rwidth)rwidth=i+1;
        if(r && i<*rw)set(r,i,d);
    }
    if(!q){*qw=qwidth;*rw=rwidth;}
}
bool n7_divmod(m1_nat*q,m1_nat*r,const m1_nat*x,const m1_nat*y) {
    size_t a,b;if(q==r||!ready(q,x,y)||!ready(r,x,y)||!widths(x,y,&a,&b))return false;
    m1_nat Q={0},R={0},s={0};bool ok=false;
    if(m1_nat_zero(y)||a<b) {
        if(!room(&Q,1)||m1_nat_copy(&R,x)!=NAT_OK)goto done;
    } else {
        if(b==SIZE_MAX||!room(&s,b+1))goto done;
        size_t qw=1,rw=1;
        pass(x,y,a,b,&s,NULL,NULL,&qw,&rw);
        if(!room(&Q,qw)||!room(&R,rw))goto done;
        pass(x,y,a,b,&s,&Q,&R,&qw,&rw);
    }
    *q=Q;*r=R;Q=(m1_nat){0};R=(m1_nat){0};ok=true;
done:
    m1_nat_clear(&Q);m1_nat_clear(&R);m1_nat_clear(&s);return ok;
}
