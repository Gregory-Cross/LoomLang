/* One call = one operation of a4_nat.c by itself: price, size pass, emission. Everything seen goes to the caller, who judges it (nat_test.py).
   Built together with m1_nat.c, a1_nat.c and a4_nat.c (A4_WATCH: each word that a pass reads is reported). */
#include "a4_nat.h"
#include <stdlib.h>
#include <string.h>
#define CAP 4096
typedef struct { size_t n; struct { size_t pass,position,first,last,sweep; } at[16]; } seen;
static seen ranges;
static size_t pass_now;
static const m1_nat *X,*Y;
static unsigned char touched[2][2][CAP]; /* pass, operand, word */
void a4_reads(void *c,unsigned position,size_t first,size_t last,a4_sweep s) {
    (void)c;
    if (ranges.n<16) { ranges.at[ranges.n].pass=pass_now; ranges.at[ranges.n].position=position; ranges.at[ranges.n].first=first; ranges.at[ranges.n].last=last; ranges.at[ranges.n].sweep=s; }
    ++ranges.n;
}
void a4_watch(const m1_nat *n,size_t i) { if (i<CAP) { if (n==X) touched[pass_now][0][i]=1; if (n==Y) touched[pass_now][1][i]=1; } }
void a1_bit(void *c,unsigned p,size_t i,unsigned v) { (void)c; (void)p; (void)i; (void)v; }
/* out: [0] quoted, [1..13] the quote, [14] width, [15] second width, [16] emission answered, [17] words of z, [18] words of r, [19] ranges, then the ranges */
void drive(int op,uint32_t *x,size_t nx,uint32_t *y,size_t ny,size_t grant,uint64_t *out,uint32_t *z,uint32_t *r2,unsigned char *t) {
    m1_nat a={nx,x},b={ny,y},q={0},r={0};
    size_t wa,wb,w=0,w2=0;
    a4_quote u; memset(&u,0,sizeof u); memset(out,0,20*sizeof *out); memset(touched,0,sizeof touched);
    X=&a; Y=&b; ranges.n=0; pass_now=0;
    m1_nat_width(&a,&wa); m1_nat_width(&b,&wb);
    out[0]=a4_price((a4_op)op,wa,wb,m1_nat_zero(&b),grant,&u);
    uint64_t f[]={u.row,u.a,u.b,u.p,u.R,u.T,u.gamma,u.w,u.c,u.form,u.lo,u.hi,u.m};
    memcpy(out+1,f,sizeof f);
    if (out[0]!=A4_QUOTED || u.row==A4_ZERO_DIVISOR) return;
    uint32_t *scratch=calloc(ny,sizeof *scratch);
    a4_shift s={0};
    if (op==A4_MUL) w=nat_size_mul(&a,&b,&u,NULL);
    else if (op==A4_SHL) w=(s=nat_size_shl(&a,&b,&u,NULL)).width;
    else if (op==A4_SHR) w=(s=nat_size_shr(&b,&u,NULL)).width;
    else if (op==A4_DIVMOD) { if (u.row==A4_FUNDED) nat_size_divmod(&a,&b,&u,scratch,NULL,&w,&w2); else { w=1; w2=wa; } }
    else w=nat_size_bits((a4_op)op,&a,&b,&u,NULL);
    out[14]=w; out[15]=w2;
    if (w>32*CAP-32) { free(scratch); return; }
    pass_now=1;
    bool ok=a1_reserve(&q,w) && (op!=A4_DIVMOD || a1_reserve(&r,w2));
    if (ok) ok=op==A4_MUL?nat_mul(&q,&a,&b,NULL):op==A4_SHL?nat_shl(&q,&a,&s,NULL):op==A4_SHR?nat_shr(&q,&a,&s,NULL):
        op==A4_DIVMOD?nat_divmod(u.row,&q,&r,&a,&b,scratch,NULL):nat_bits((a4_op)op,&q,&a,&b,w,NULL);
    out[16]=ok; out[17]=q.count; out[18]=r.count; out[19]=ranges.n;
    for (size_t i=0;i<ranges.n && i<16;++i) memcpy(out+20+5*i,&ranges.at[i],5*sizeof(size_t));
    memcpy(z,q.limbs,q.count*4); if (r.count) memcpy(r2,r.limbs,r.count*4);
    memcpy(t,touched,sizeof touched);
    m1_nat_clear(&q); m1_nat_clear(&r); free(scratch);
}
void price(int op,size_t a,size_t b,int zero,size_t grant,uint64_t *out) {
    a4_quote u; memset(&u,0,sizeof u);
    out[0]=a4_price((a4_op)op,a,b,zero,grant,&u);
    uint64_t f[]={u.row,u.a,u.b,u.p,u.R,u.T,u.gamma,u.w,u.c,u.form,u.lo,u.hi,u.m};
    memcpy(out+1,f,sizeof f);
}
/* A caller's mistake: a destination of z words, a told width or shift. Answers what the emission says; *after = is the destination still all zero? */
int misuse(int op,int row,uint32_t *x,size_t nx,uint32_t *y,size_t ny,size_t zwords,size_t rwords,size_t width,size_t amount,int zero,int scratched,uint32_t *z,uint32_t *r2) {
    m1_nat a={nx,x},b={ny,y},q={zwords,z},r={rwords,r2};
    a4_shift s={width,amount,zero};
    uint32_t *scratch=scratched?calloc(ny,4):NULL;
    int ok=op==A4_MUL?nat_mul(&q,&a,&b,NULL):op==A4_SHL?nat_shl(&q,&a,&s,NULL):op==A4_SHR?nat_shr(&q,&a,&s,NULL):
        op==A4_DIVMOD?nat_divmod((a4_row)row,&q,&r,&a,&b,scratch,NULL):nat_bits((a4_op)op,&q,&a,&b,width,NULL);
    free(scratch);
    return ok;
}
