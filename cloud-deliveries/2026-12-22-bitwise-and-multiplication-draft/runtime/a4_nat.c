/* Multiplication, division, shifts and bitwise operations on naturals of any length. PROPOSED, for a later edition.

   B = 2^32. A natural x has x->count = n >= 1 words, the lowest first, and V(x) = sum x_i B^i. Its highest word is not zero, except that
   zero is the one word 0. So a positive x has B^(n-1) <= V(x) < B^n, and its width a = bits(V(x)) gives n = (a-1)/32+1. All operands are
   like that (m1_nat.c and every emission below keep it), and a, b in a quote are their true widths. Operands are only read, so x and y may
   be one and the same natural. Destinations and scratch are the caller's alone. */
#include "a4_nat.h"
#ifdef A4_WATCH
void a4_watch(const m1_nat *,size_t);
#endif

/* Every digit of an operand comes through here. A check can watch it. */
static uint32_t word(const m1_nat *x,size_t i) {
#ifdef A4_WATCH
    a4_watch(x,i);
#endif
    return x->limbs[i];
}
static uint32_t padded(const m1_nat *x,size_t i) { return i<x->count ? word(x,i) : 0; }
static size_t width(size_t n) { size_t k=1; while (n>>=1) ++k; return k; }

/* MUL.md, DIVMOD.md, DIVMOD-ZERO.md, SHIFT.md and BITWISE.md give each line. No sum or product here wraps:
   m <= SIZE_MAX/64, so any sum of at most 16 widths is at most SIZE_MAX/4, and 8p <= 8*(bits of a size_t) with all the constants is
   less than SIZE_MAX/8 for every size_t of 32 bits or more. A product ab or a(b+1) is formed only after a division has shown that 8 times
   it is at most SIZE_MAX/2. 2^b is formed only for b <= bits(size_t)-4, so 2*2^b <= SIZE_MAX/8+1. A price beyond that is A4_CAPACITY,
   although a few of the prices next to the bound would fit. */
a4_quoted a4_price(a4_op op,size_t a,size_t b,bool zero,size_t grant,a4_quote *q) {
    size_t m=a>b ? a : b,least=a<b ? a : b;
    if (!a || !b) return A4_CAPACITY;
    /* SHL first: b >= bits(W)+2 proves w > 2^(b-1) > W, since W < 2^bits(W) <= 2^(b-2), b >= 3, and w > R = a+2^b-1 >= 2^b. */
    if (op==A4_SHL && b>=2 && b-2>=grant) {
        *q=(a4_quote){.a=a,.b=b,.m=m};
        q->form=a==1 ? A4_POINT_INTERVAL : A4_INTERVAL;
        return A4_CERTIFIED; /* lo and hi are a+2^(b-1) and a+2^b-1. The record writes them from a and b */
    }
    if (m>SIZE_MAX/64) return A4_CAPACITY;
    const size_t digits=width(SIZE_MAX);
    size_t p=width(2*(a+b+2)),R=0,T=4*p,gamma=0,c=0,lo=0,hi=0;
    a4_row row=A4_ONE;
    a4_form form=A4_INTERVAL;
    switch (op) {
    case A4_MUL:
        if (a>SIZE_MAX/16/b) return A4_CAPACITY;
        R=a+b; T=8*p; gamma=2*(a*b+R);
        form=A4_PAIR;
        if (least==1) { lo=1; hi=m; } else { lo=R-1; hi=R; }
        break;
    case A4_DIVMOD:
        if (zero) { row=A4_ZERO_DIVISOR; R=3; T=0; gamma=1; c=3; break; }
        R=3+(a<b ? 1 : a-b+1)+least; T=8*p; gamma=2*R;
        if (a<b) { row=A4_SHORT; c=a+4; break; }
        if (a>SIZE_MAX/16/(b+1)) return A4_CAPACITY;
        row=A4_FUNDED; T+=b+1; gamma+=8*a*(b+1);
        lo=b==1 ? a+4 : 5; hi=b==1 ? a+4 : R;
        break;
    case A4_SHL: {
        if (b>digits-4) return A4_CAPACITY;
        size_t most=((size_t)1<<b)-1,fewest=b==1 ? 0 : (size_t)1<<(b-1);
        R=a+most; p=width(2*(R+2)); T=4*p; gamma=b+1+R;
        lo=a+fewest; hi=R;
        if (a==1 && b>1) form=A4_POINT_INTERVAL; /* at b==1 the widths are 1 and 2 */
        break;
    }
    case A4_SHR: {
        p=width(2*(a+2)); T=4*p;
        bool gone=b>width(a); /* the amount is at least 2^(b-1) >= 2^bits(a) > a. Below, b <= bits(a), so the powers fit */
        size_t fewest=gone || b==1 ? 0 : (size_t)1<<(b-1);
        size_t most=gone ? a : b==1 ? 1 : 2*fewest-1;
        R=gone ? 1 : a>fewest+1 ? a-fewest : 1;
        gamma=(gone ? 0 : b)+R;
        lo=a>most+1 ? a-most : 1; hi=R;
        break;
    }
    case A4_AND:
        R=least; gamma=2*(m+1); lo=a==b ? a : 1; hi=least;
        break;
    case A4_OR:
        R=m; gamma=2*(m+1); lo=hi=m;
        break;
    case A4_XOR:
        R=m; gamma=2*(m+1); lo=a==b ? 1 : m; hi=a!=b ? m : a>1 ? a-1 : 1;
        break;
    }
    *q=(a4_quote){.row=row,.a=a,.b=b,.m=m,.p=p,.R=R,.T=T,.gamma=gamma,.w=a+b+R+T+gamma,.c=c,.form=form,.lo=lo,.hi=hi};
    return A4_QUOTED;
}

/* The columns 0..n-1 of the product, one after the other. Column k is the sum of x_i y_(k-i) and of the carry of column k-1, and gives the word k.
   Only that sum and the highest word that is not zero are kept (MUL.md: "a bounded column index, input positions, sum/carry and highest
   nonzero digit position"), so sizing needs no copy of the product, and z may be NULL.
   The sum is high*2^64+low. A column has at most min(nx,ny) products. Each is at most (B-1)^2 = B^2-2B+1 < 2^64, so an addition to low
   carries at most once, and high counts the carries. By induction the carry into a column is less than min(nx,ny)*B: a column's sum is less
   than min(nx,ny)*(B^2-2B+1)+min(nx,ny)*B < min(nx,ny)*B^2, and its carry is that over B. min(nx,ny) < 2^62 words fit in memory, so
   high <= min(nx,ny) fits, and so does the carry, in which the low part of high moves up by 32 places and the rest stays in high.
   Before column k: z_0..z_(k-1), taken with the carry times B^k, are the sum of x_i y_j B^(i+j) over i+j < k. The step adds the products
   with i+j = k and splits off the low word, which keeps this true for k+1. If n >= nx+ny-1, no product is left after the last column, so the
   words and the final carry times B^n are V(x)V(y). The result is that carry, or 1 if a part of it is in high.
   For n = nx+ny the product is less than B^n and the carry is 0. */
static uint64_t columns(uint32_t *z,size_t n,const m1_nat *x,const m1_nat *y,size_t *top,uint32_t *digit) {
    uint64_t low=0,high=0;
    *top=0; *digit=0;
    for (size_t k=0;k<n;++k) {
        size_t i=k<y->count ? 0 : k-(y->count-1);
        size_t end=k<x->count ? k+1 : x->count; /* i < end only if column k has a product */
        for (;i<end;++i) {
            uint64_t v=(uint64_t)word(x,i)*word(y,k-i);
            low+=v;
            high+=low<v;
        }
        uint32_t v=(uint32_t)low;
        if (z) z[k]=v;
        if (v) { *top=k; *digit=v; }
        low=low>>32|high<<32;
        high>>=32;
    }
    return high ? 1 : low;
}
size_t nat_size_mul(const m1_nat *x,const m1_nat *y,const a4_quote *q,void *ctx) {
    size_t top;
    uint32_t digit;
    columns(NULL,x->count+y->count,x,y,&top,&digit);
    a4_reads(ctx,1,0,q->a-1,A4_COLUMN);
    a4_reads(ctx,2,0,q->b-1,A4_COLUMN);
    return 32*top+width(digit); /* width(0) is 1, so a zero product has width 1. The width is at most a+b, which is q->R */
}
/* A width c of the product has (c-1)/32+1 words. For a positive product c >= a+b-1, so these are at least nx+ny-1: with a = 32(nx-1)+s and
   b = 32(ny-1)+t, where s,t >= 1, c-1 >= 32(nx+ny-2)+s+t-2. So every product is in a column that is computed, or both sides are zero. */
bool nat_mul(m1_nat *z,const m1_nat *x,const m1_nat *y) {
    size_t top;
    uint32_t digit;
    if (z->count>x->count+y->count) return false;
    uint64_t left=columns(z->limbs,z->count,x,y,&top,&digit);
    bool zero=m1_nat_zero(x) || m1_nat_zero(y);
    return !left && top==z->count-1 && (zero ? z->count==1 : z->count>=x->count+y->count-1);
}

/* BITWISE.md: from the highest column at which the result can have a 1 (min(a,b)-1 for AND, else m-1) down to the first 1. Whole words show the
   same: the digits of f(x,y) in word i are f of the two words, and padded words are the zeros above a width. The bound is a safe one, so
   every word above it is zero, and so are the digits above the bound in its own word. The scan ends at the word that holds the highest 1,
   or after word 0 with 0.
   "At column i, a slot whose width is at most i supplies zero from its header and performs no payload read." So for OR and XOR on unequal
   widths only the longer operand is read: the scan ends at its first digit, a 1. Otherwise both operands reach over the first column. */
static uint32_t apply(a4_op op,uint32_t v,uint32_t w) { return op==A4_AND ? v&w : op==A4_OR ? v|w : v^w; }
size_t nat_size_bits(a4_op op,const m1_nat *x,const m1_nat *y,const a4_quote *q,void *ctx) {
    size_t top=q->R,i=(top-1)/32;
    uint32_t v;
    if (op!=A4_AND && q->a!=q->b) v=word(q->a>q->b ? x : y,i);
    else while (!(v=apply(op,word(x,i),word(y,i))) && i) --i;
    size_t c=32*i+width(v);
    for (unsigned k=1;k<=2;++k) {
        size_t own=k==1 ? q->a : q->b;
        if (own>top) own=top;
        if (own>=c) a4_reads(ctx,k,own-1,c-1,A4_COLUMN);
    }
    return c;
}
bool nat_bits(a4_op op,m1_nat *z,const m1_nat *x,const m1_nat *y) {
    size_t most=x->count>y->count ? x->count : y->count;
    for (size_t i=0;i<z->count;++i) z->limbs[i]=apply(op,padded(x,i),padded(y,i));
    /* AND has nothing above the shorter operand, and in a right destination the words above are zeros for the others too. */
    if (op==A4_AND) most=x->count<y->count ? x->count : y->count;
    for (size_t i=z->count;i<most;++i) if (apply(op,padded(x,i),padded(y,i))) return false;
    return z->count==1 || z->limbs[z->count-1];
}

/* The amount, a number of width b. It fits: for SHL w was quoted, so b <= bits(size_t)-4. For SHR b <= bits(a). */
static size_t amount_of(const m1_nat *n) {
    size_t v=0;
    for (size_t i=n->count;i--;) v=v<<16<<16|word(n,i); /* two steps, as a size_t may have 32 bits */
    return v;
}
/* The width is a+n <= a+2^b-1 = R, so it fits as R does. Only a header a = 1 can stand for zero, and only then x is read. */
a4_shift nat_size_shl(const m1_nat *x,const m1_nat *n,const a4_quote *q,void *ctx) {
    size_t amount=amount_of(n);
    a4_reads(ctx,2,q->b-1,0,A4_AMOUNT);
    if (q->a==1) {
        a4_reads(ctx,1,0,0,A4_ZERO_TEST);
        if (!word(x,0)) return (a4_shift){1,amount,true};
    }
    return (a4_shift){q->a+amount,amount,false};
}
/* If b > bits(a), the amount is over a and is not read. A zero shifted by nothing has a = 1 > n = 0 and is copied, as the page has it. */
a4_shift nat_size_shr(const m1_nat *n,const a4_quote *q,void *ctx) {
    if (q->b>width(q->a)) return (a4_shift){1,0,true};
    size_t amount=amount_of(n);
    a4_reads(ctx,2,q->b-1,0,A4_AMOUNT);
    return amount<q->a ? (a4_shift){q->a-amount,amount,false} : (a4_shift){1,amount,true};
}
/* n = 32k+s with s < 32. The word j of V(x)2^n is made of the word j-k, moved up by s, and of the top s digits of the word below it. The two
   words side by side are one number of 64 digits, and what is wanted are its digits 32-s..63-s. So no shift is by more than 32 places.
   Words of x outside 0..count-1 are zeros. A reserved destination is zero already, so a zero result needs no digit of x. */
bool nat_shl(m1_nat *z,const m1_nat *x,const a4_shift *shift) {
    if (z->count!=(shift->width-1)/32+1) return false;
    if (shift->zero) return true;
    size_t k=shift->amount/32;
    unsigned s=shift->amount%32;
    for (size_t j=k;j<z->count;++j) {
        uint64_t pair=(uint64_t)padded(x,j-k)<<32|(j>k ? padded(x,j-k-1) : 0);
        z->limbs[j]=(uint32_t)(pair>>(32-s));
    }
    return z->count==1 || z->limbs[z->count-1];
}
/* The word j of the quotient by 2^n: the digits s..s+31 of the words j+k and j+k+1 side by side. For n < a the words j+k are below
   count, since j <= (a-n-1)/32 and so 32(j+k) <= a-1. */
bool nat_shr(m1_nat *z,const m1_nat *x,const a4_shift *shift) {
    if (z->count!=(shift->width-1)/32+1) return false;
    if (shift->zero) return true;
    size_t k=shift->amount/32;
    unsigned s=shift->amount%32;
    for (size_t j=0;j<z->count;++j) {
        uint64_t pair=(uint64_t)(s ? padded(x,j+k+1) : 0)<<32|word(x,j+k);
        z->limbs[j]=(uint32_t)(pair>>s);
    }
    return z->count==1 || z->limbs[z->count-1];
}

/* DIVMOD.md divides digit by digit with one rolling remainder below the divisor. This is the same division in base B, with the estimate of
   Knuth's Algorithm D for a digit of the quotient. The remainder s is the only scratch: N words for a divisor of N words, thus fewer than
   b+32 digits. Neither operand is copied. The divisor and the dividend are moved up by k places, digit by digit as they are used.

   One word, N = 1. s < y before each step, so v = sB+x_i < yB: the digit v/y is less than B and the new s = v mod y is less than y.

   N >= 2. k is the number of zeros above the top digit of y, 0 <= k <= 31. D = V(y)2^k has N words d_i, and d_(N-1) >= B/2.
   U = V(x)2^k has the words u_0..u_nx, where u_nx < 2^k. The quotient of U by D is that of x by y, and its remainder is 2^k times that of x by y.
   Start: s is the top N words of U. Its top word is u_nx < 2^k <= 2^31 <= d_(N-1), so s < D.
   Step j, from nx-N down to 0: with s < D let M = sB+u_j, which is less than DB. Its digit q = floor(M/D) is less than B, and the new s is M-qD < D.
   Then s and the digits so far are remainder and quotient of floor(U/B^j) by D, by induction, and for j = 0 of U.
   Estimate. Let t, t', t'' be the three top words of M, e = d_(N-1), f = d_(N-2). t <= e because s < D. Take g = floor((tB+t')/e), or B-1 if
   t = e, and r = tB+t'-ge.
     q <= g: M >= qD gives tB+t' >= qe, and q <= B-1.
     g <= q+2: M < (q+1)D gives tB+t' < (q+1)(e+1), so g < q+1+(q+1)/e <= q+3, as q+1 <= B <= 2e.
     r does not wrap: it is less than e for t < e, and e+t' < 2B for t = e.
     The test gf > rB+t'' has no more than 64 digits, as gf < B^2; for r >= B it is false, since rB >= B^2. With E = eB+f it says
     gE > (tB+t')B+t''.
       If it holds, then gD >= gEB^(N-2) >= ((tB+t')B+t''+1)B^(N-2) > M, so g > q, and taking 1 from g leaves q <= g <= q+1.
       If not, then g <= q+1 already: g >= q+2 would give M >= gEB^(N-2) >= (q+2)EB^(N-2), but
       M < (q+1)D < (q+1)(E+1)B^(N-2) <= (q+2)EB^(N-2), as q+1 <= B <= E.
     So one test is enough. Repeating it, as is often done, would only save some of the rare additions below.
   Subtraction of gD from M, from the lowest word up. M has the words u_j, s_0, .., s_(N-1). The word i of the difference goes to s_i, whose
   old value is the word i+1 of M and is kept in `next` first. carry <= B-1 always: v = gd_i+carry <= (B-1)^2+(B-1) = (B-1)B, so its high part is
   at most B-1, and if it is B-1, then v = (B-1)B, its low word is 0 and there is no borrow. After the N words the top word of M is left
   in `next`. If g = q, the difference is below D < B^N, so next = carry. If g = q+1, the difference is negative and at least -D, so
   next < carry. Then D is added once. The carry out of the N words is the one that the borrow took, and s = M-qD.

   A quotient word goes to z only within z's words. The highest one that is not zero gives the width. The width of the remainder is
   that of s without the k zeros below it, or 1. */
static uint32_t moved(const m1_nat *x,size_t i,unsigned k) { /* the word i of V(x)2^k, for k <= 31 and i <= count */
    uint64_t pair=(uint64_t)padded(x,i)<<32|(i ? word(x,i-1) : 0);
    return (uint32_t)(pair>>(32-k));
}
static unsigned divide(m1_nat *z,uint32_t *s,const m1_nat *x,const m1_nat *y,size_t *quotient,size_t *remainder) {
    size_t N=y->count,j=x->count-N+1;
    unsigned k=0;
    *quotient=1;
    if (N==1) {
        uint32_t d=word(y,0);
        s[0]=0;
        while (j--) {
            uint64_t v=(uint64_t)s[0]<<32|word(x,j);
            uint32_t g=(uint32_t)(v/d);
            s[0]=(uint32_t)(v%d);
            if (g && *quotient==1) *quotient=32*j+width(g);
            if (z && j<z->count) z->limbs[j]=g;
        }
        *remainder=width(s[0]);
        return 0;
    }
    while (!(word(y,N-1)<<k>>31)) ++k;
    const uint64_t e=moved(y,N-1,k),f=moved(y,N-2,k);
    for (size_t i=0;i<N;++i) s[i]=moved(x,j+i,k);
    while (j--) {
        uint32_t next=moved(x,j,k);
        const uint64_t head=(uint64_t)s[N-1]<<32|s[N-2],third=N>2 ? s[N-3] : next;
        uint64_t g=s[N-1]==e ? UINT32_MAX : head/e;
        const uint64_t r=head-g*e;
        if (r<=UINT32_MAX && g*f>(r<<32|third)) --g;
        uint64_t carry=0;
        uint32_t below=0;
        for (size_t i=0;i<N;++i) {
            uint32_t digit=word(y,i),d=(uint32_t)(((uint64_t)digit<<32|below)>>(32-k)),old=next;
            uint64_t v=g*d+carry;
            below=digit;
            next=s[i];
            carry=(v>>32)+(old<(uint32_t)v);
            s[i]=old-(uint32_t)v;
        }
        if (next<carry) {
            --g;
            carry=0;
            for (size_t i=0;i<N;++i) {
                carry+=(uint64_t)s[i]+moved(y,i,k);
                s[i]=(uint32_t)carry;
                carry>>=32;
            }
        }
        if (g && *quotient==1) *quotient=32*j+width(g);
        if (z && j<z->count) z->limbs[j]=(uint32_t)g;
    }
    size_t i=N-1;
    while (i && !s[i]) --i;
    *remainder=s[i] ? 32*i+width(s[i])-k : 1;
    return k;
}
/* The row A4_FUNDED has a >= b, so x has at least as many words as y. The divisor is positive. */
void nat_size_divmod(const m1_nat *x,const m1_nat *y,const a4_quote *q,uint32_t *scratch,void *ctx,size_t *quotient,size_t *remainder) {
    divide(NULL,scratch,x,y,quotient,remainder);
    a4_reads(ctx,1,q->a-1,0,A4_DIVIDEND);
    a4_reads(ctx,2,q->b-1,0,A4_DIVISOR);
}
/* Row A4_SHORT: a < b, so the quotient is the zero that is there already and the remainder is x (DIVMOD.md, "copies the a-digit remainder"). */
bool nat_divmod(m1_nat *quotient,m1_nat *remainder,const m1_nat *x,const m1_nat *y,uint32_t *scratch) {
    size_t q,r;
    if (!scratch) {
        if (quotient->count!=1 || remainder->count!=x->count) return false;
        for (size_t i=0;i<x->count;++i) remainder->limbs[i]=word(x,i);
        return true;
    }
    unsigned k=divide(quotient,scratch,x,y,&q,&r);
    if (quotient->count!=(q-1)/32+1 || remainder->count!=(r-1)/32+1) return false;
    for (size_t i=0;i<remainder->count;++i)
        remainder->limbs[i]=(uint32_t)(((uint64_t)(i+1<y->count ? scratch[i+1] : 0)<<32|scratch[i])>>k);
    return true;
}
