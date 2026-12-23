/* The patched functions behind the calls of the delivered ones, in the order of the edition: widths, sizes, room, digits.
   Also a model of how a caller uses them. 0 done, 1 refused for size, 2 no room, 3 fault of the caller. */
#include "nat7.h"
int why;
static bool one(m1_nat *z,size_t w,bool ok) { (void)w; if (!ok) { m1_nat_clear(z); why=3; } return ok; }
#define WIDTHS size_t a,b; why=1; if (m1_nat_width(x,&a)||m1_nat_width(y,&b)||a>SIZE_MAX-b) return false; why=0
#define ROOM(z,w) if (!a1_reserve(z,w)) { why=2; return false; }
bool t7_mul(m1_nat *z,const m1_nat *x,const m1_nat *y) { WIDTHS; size_t w=n7_size_mul(x,a,y,b); ROOM(z,w) return one(z,w,n7_mul(z,w,x,a,y,b)); }
static bool bits(n7_logic op,m1_nat *z,const m1_nat *x,const m1_nat *y) { WIDTHS; size_t w=n7_size_bits(op,x,a,y,b); ROOM(z,w) return one(z,w,n7_bits(op,z,w,x,a,y,b)); }
bool t7_and(m1_nat *z,const m1_nat *x,const m1_nat *y) { return bits(N7_AND,z,x,y); }
bool t7_or(m1_nat *z,const m1_nat *x,const m1_nat *y) { return bits(N7_OR,z,x,y); }
bool t7_xor(m1_nat *z,const m1_nat *x,const m1_nat *y) { return bits(N7_XOR,z,x,y); }
bool t7_shl(m1_nat *z,const m1_nat *x,const m1_nat *y) { WIDTHS; n7_shift s; if (!n7_size_shl(&s,x,a,y,b)) { why=1; return false; } ROOM(z,s.width) return one(z,s.width,n7_shl(z,&s,x,a)); }
bool t7_shr(m1_nat *z,const m1_nat *x,const m1_nat *y) { WIDTHS; n7_shift s=n7_size_shr(a,y,b); ROOM(z,s.width) return one(z,s.width,n7_shr(z,&s,x,a)); }
bool t7_divmod(m1_nat *q,m1_nat *r,const m1_nat *x,const m1_nat *y) {
    WIDTHS; m1_nat s={0}; size_t qw=1,rw=a;
    bool nought=m1_nat_zero(y),longer=!nought && a>=b,ok=false;
    if (longer && !a1_reserve(&s,b+1)) { why=2; return false; }
    if (longer && !n7_size_divmod(&qw,&rw,&s,x,a,y,b)) why=3;
    else if (!a1_reserve(q,qw) || !a1_reserve(r,rw)) why=2;
    /* the zero divisor makes no numbers in the edition; here the copy stands for the operand itself */
    else if (!(ok=longer ? n7_divmod(q,qw,r,rw,&s,x,a,y,b) : n7_short(q,r,x,a,nought ? a+1 : b))) why=3;
    m1_nat_clear(&s);
    if (!ok) { m1_nat_clear(q); m1_nat_clear(r); }
    return ok;
}
