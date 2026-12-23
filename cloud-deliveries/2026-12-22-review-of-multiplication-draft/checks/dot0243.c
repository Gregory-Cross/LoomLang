/* The reviewer's transcription into C of the VALUE-ONLY pseudocode in PROOFS.md of dot/0243. That delivery has no C text.
   Words of 32 digits, lowest first, canonical (highest word not zero, zero = one word 0). Destinations are fresh. */
#include "dot0243.h"
void dot_mul(uint32_t *z,const uint32_t *x,size_t m,const uint32_t *y,size_t n) { /* z: m+n words, zero before */
    for (size_t i=0;i<m;++i) {
        uint64_t carry=0;
        for (size_t j=0;j<n;++j) {
            uint64_t v=(uint64_t)x[i]*y[j]+z[i+j]+carry;
            z[i+j]=(uint32_t)v; carry=v>>32;
        }
        z[i+n]=(uint32_t)carry;
    }
}
/* Binary prefixes, highest digit first: s = 2r+x, one conditional subtraction. r: n+1 words (b+1 digits need no more), q: m words, both zero. */
void dot_div(uint32_t *q,uint32_t *r,const uint32_t *x,size_t m,const uint32_t *d,size_t n) {
    for (size_t i=32*m;i--;) {
        uint32_t in=x[i/32]>>(i%32)&1;
        for (size_t j=0;j<=n;++j) { uint32_t up=r[j]>>31; r[j]=r[j]<<1|in; in=up; }
        int more=r[n]!=0;
        size_t j=n;
        while (!more && j--) if (r[j]!=d[j]) { more=r[j]>d[j] ? 1 : -1; }
        if (more>=0) { /* s >= d */
            uint64_t borrow=0;
            for (size_t k=0;k<=n;++k) {
                uint64_t v=(uint64_t)r[k]-(k<n ? d[k] : 0)-borrow;
                r[k]=(uint32_t)v; borrow=v>>63;
            }
            q[i/32]|=(uint32_t)1<<(i%32);
        }
    }
}
uint32_t dot_word(uint32_t *q,const uint32_t *x,size_t m,uint32_t d) { /* one-word divisor */
    uint64_t r=0;
    while (m--) { uint64_t s=r<<32|x[m]; q[m]=(uint32_t)(s/d); r=s%d; }
    return (uint32_t)r;
}
