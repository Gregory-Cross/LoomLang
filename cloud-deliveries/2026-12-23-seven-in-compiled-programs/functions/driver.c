/* The harness for a4_nat.c, a shared library that compare.py calls. It prepares buffers, calls the functions in the order that a4_nat.h gives,
   and looks at everything but the numbers, which compare.py holds against Python's integers.
   Each buffer has guard words on both sides. They are compared after each call, here and in ordinary code. */
#include "a4_nat.h"
#include <string.h>
#ifdef WITH_NAT7
#include "nat7.h"
#endif
enum { ROOM=4096,GUARD=16,RANGES=8 };
/* What h_faults can say: a guard word changed; an operand changed; a word was read that has no digit in a reported range; a word was asked for
   that no operand has; a destination header changed; a range names no operand. */
enum { F_GUARD=1,F_OPERAND=2,F_READ=4,F_WHERE=8,F_HEADER=16,F_RANGE=32 };
enum { BX,BY,BZ,BR,BS,BUFFERS };
static uint32_t space[BUFFERS][GUARD+ROOM+GUARD],copy[2][ROOM];
static size_t used[BUFFERS];
static m1_nat X,Y,Z,R;
static const m1_nat *V; /* &Y, or &X if one number is in both places */
static bool seen[2][ROOM];
uint64_t h_ranges[2*RANGES][4],h_faults,h_n,h_from,h_touched;
unsigned long a4_hits[6][5]; /* filled only by the counting copy */

void a1_bit(void *c,unsigned p,size_t i,unsigned v) { (void)c; (void)p; (void)i; (void)v; }
void a4_watch(const m1_nat *,size_t);
void a4_watch(const m1_nat *n,size_t i) {
    if ((n!=&X && n!=&Y) || i>=n->count) { h_faults|=F_WHERE; return; }
    seen[n==&Y][i]=true; h_touched=1;
}
void a4_reads(void *ctx,unsigned position,size_t first,size_t last,a4_sweep sweep) {
    (void)ctx;
    if (position<1 || position>2 || h_n==2*RANGES) { h_faults|=F_RANGE; return; }
    uint64_t *r=h_ranges[h_n++];
    r[0]=position; r[1]=first; r[2]=last; r[3]=(uint64_t)sweep;
}
static uint32_t *room(int b,size_t n,uint32_t fill) {
    uint32_t *p=space[b];
    used[b]=n;
    for (size_t i=0;i<GUARD;++i) p[i]=p[GUARD+n+i]=UINT32_C(0xC0DE0000)+(uint32_t)i;
    for (size_t i=0;i<n;++i) p[GUARD+i]=fill;
    return p+GUARD;
}
/* The start and the end of a pass. The ranges h_from..h_n-1 are those of this pass. */
static void begin(void) { memset(seen,0,sizeof seen); h_from=h_n; h_touched=0; }
static void end(void) {
    for (int b=0;b<BUFFERS;++b) for (size_t i=0;i<GUARD;++i) {
        uint32_t g=UINT32_C(0xC0DE0000)+(uint32_t)i;
        if (space[b][i]!=g || space[b][GUARD+used[b]+i]!=g) h_faults|=F_GUARD;
    }
    if (memcmp(copy[0],X.limbs,4*X.count) || memcmp(copy[1],Y.limbs,4*Y.count)) h_faults|=F_OPERAND;
    for (unsigned k=0;k<2;++k) for (size_t i=0;i<ROOM;++i) if (seen[k][i]) {
        bool told=false;
        for (uint64_t j=h_from;j<h_n;++j) {
            const uint64_t *r=h_ranges[j],lo=r[1]<r[2] ? r[1] : r[2],hi=r[1]<r[2] ? r[2] : r[1];
            if ((V==&X || r[0]==k+1) && lo/32<=i && i<=hi/32) told=true;
        }
        if (!told) h_faults|=F_READ;
    }
}
void h_load(const char *x,size_t nx,const char *y,size_t ny,int same);
void h_load(const char *x,size_t nx,const char *y,size_t ny,int same) {
    h_faults=h_n=0;
    X=(m1_nat){nx,room(BX,nx,0)}; Y=(m1_nat){ny,room(BY,ny,0)};
    memcpy(X.limbs,x,4*nx); memcpy(copy[0],x,4*nx);
    memcpy(Y.limbs,y,4*ny); memcpy(copy[1],y,4*ny);
    V=same ? &X : &Y;
    room(BZ,1,0); room(BR,1,0); room(BS,1,0);
}
const uint32_t *h_result(int second);
const uint32_t *h_result(int second) { return space[second ? BR : BZ]+GUARD; }

int h_price(int op,size_t a,size_t b,int zero,size_t grant,uint64_t *out);
int h_price(int op,size_t a,size_t b,int zero,size_t grant,uint64_t *out) {
    a4_quote q={0};
    a4_quoted r=a4_price((a4_op)op,a,b,zero!=0,grant,&q);
    const uint64_t v[]={(uint64_t)q.row,q.a,q.b,q.m,q.p,q.R,q.T,q.gamma,q.w,q.c,(uint64_t)q.form,q.lo,q.hi};
    memcpy(out,v,sizeof v);
    return (int)r;
}
/* One emission with everything told by the caller. The destinations have n and m words, all zero, as a1_reserve gives them. */
int h_emit(int op,int row,size_t n,size_t m,size_t width,size_t amount,int zero,int scratch);
int h_emit(int op,int row,size_t n,size_t m,size_t width,size_t amount,int zero,int scratch) {
    a4_shift s={width,amount,zero!=0};
    Z=(m1_nat){n,room(BZ,n,0)}; R=(m1_nat){m,room(BR,m,0)};
    uint32_t *t=room(BS,V->count,UINT32_C(0xA5A5A5A5)); /* what scratch held before must not matter */
    bool ok;
    begin();
    switch ((a4_op)op) {
    case A4_MUL: ok=nat_mul(&Z,&X,V,NULL); break;
    case A4_DIVMOD: ok=nat_divmod((a4_row)row,&Z,&R,&X,V,scratch ? t : NULL,NULL); break;
    case A4_SHL: ok=nat_shl(&Z,&X,&s,NULL); break;
    case A4_SHR: ok=nat_shr(&Z,&X,&s,NULL); break;
    case A4_AND: case A4_OR: case A4_XOR: default: ok=nat_bits((a4_op)op,&Z,&X,V,width,NULL); break;
    }
    if (Z.count!=n || R.count!=m || Z.limbs!=space[BZ]+GUARD || R.limbs!=space[BR]+GUARD) h_faults|=F_HEADER;
    end();
    return ok;
}
/* The whole way: price, size pass, room, emission. out: the quote (13), the two widths, amount, mark, the number of size ranges.
   0 emission refused, 1 done, 2 no price, 3 zero divisor, so no numbers, 4 a result over the room of this harness: sized only. */
int h_run(int op,size_t grant,uint64_t *out);
int h_run(int op,size_t grant,uint64_t *out) {
    size_t a,b,c=0,d=1,n=0,m=0;
    a4_quote q; a4_shift s={0,0,false};
    if (m1_nat_width(&X,&a) || m1_nat_width(V,&b)) return 2;
    if (h_price(op,a,b,m1_nat_zero(V),grant,out)!=A4_QUOTED) return 2;
    (void)a4_price((a4_op)op,a,b,m1_nat_zero(V),grant,&q);
    if (q.row==A4_ZERO_DIVISOR) return 3;
    uint32_t *t=room(BS,V->count,UINT32_C(0x5A5A5A5A));
    begin();
    switch ((a4_op)op) {
    case A4_MUL: c=nat_size_mul(&X,V,&q,NULL); break;
    case A4_DIVMOD: if (q.row==A4_SHORT) { c=1; d=a; } else nat_size_divmod(&X,V,&q,t,NULL,&c,&d); break;
    case A4_SHL: s=nat_size_shl(&X,V,&q,NULL); c=s.width; break;
    case A4_SHR: s=nat_size_shr(V,&q,NULL); c=s.width; break;
    case A4_AND: case A4_OR: case A4_XOR: default: c=nat_size_bits((a4_op)op,&X,V,&q,NULL); break;
    }
    end();
    out[13]=c; out[14]=d; out[15]=s.amount; out[16]=s.zero; out[17]=h_n;
    if (!a1_space(c,&n) || !a1_space(d,&m) || n>ROOM || m>ROOM) return 4;
    return h_emit(op,(int)q.row,n,m,c,s.amount,s.zero,1);
}
#ifdef WITH_NAT7
/* The second computation, on the same operands. The results go where h_result shows them, their word counts to out. */
int h_nat7(int op,uint64_t *out);
int h_nat7(int op,uint64_t *out) {
    size_t a,b,c=1,d=1;
    m1_nat z={0},r={0},t={0}; n7_shift s={1,0,true}; bool ok=true;
    if (m1_nat_width(&X,&a) || m1_nat_width(V,&b)) return 0;
    n7_logic k=op==A4_AND ? N7_AND : op==A4_OR ? N7_OR : N7_XOR;
    if (op==A4_MUL) c=n7_size_mul(&X,a,V,b);
    else if (op==A4_DIVMOD) { if (a<b) d=a; else ok=a1_reserve(&t,b+1) && n7_size_divmod(&c,&d,&t,&X,a,V,b); }
    else if (op==A4_SHL) { ok=n7_size_shl(&s,&X,a,V,b); c=s.width; }
    else if (op==A4_SHR) { s=n7_size_shr(a,V,b); c=s.width; }
    else c=n7_size_bits(k,&X,a,V,b);
    if (ok && c<=32*ROOM && a1_reserve(&z,c) && a1_reserve(&r,d)) {
        ok=op==A4_MUL ? n7_mul(&z,c,&X,a,V,b) : op==A4_DIVMOD ? (a<b ? n7_short(&z,&r,&X,a,b) : n7_divmod(&z,c,&r,d,&t,&X,a,V,b)) :
           op==A4_SHL ? n7_shl(&z,&s,&X,a) : op==A4_SHR ? n7_shr(&z,&s,&X,a) : n7_bits(k,&z,c,&X,a,V,b);
        memcpy(room(BZ,z.count,0),z.limbs,4*z.count); memcpy(room(BR,r.count,0),r.limbs,4*r.count);
        out[0]=z.count; out[1]=r.count;
    } else ok=false;
    m1_nat_clear(&z); m1_nat_clear(&r); m1_nat_clear(&t);
    return ok;
}
#endif
