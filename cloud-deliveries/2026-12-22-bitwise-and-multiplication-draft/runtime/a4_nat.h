#ifndef LOOM_A4_NAT_H
#define LOOM_A4_NAT_H
#include "a1_nat.h"

typedef enum { A4_MUL,A4_DIVMOD,A4_SHL,A4_SHR,A4_AND,A4_OR,A4_XOR } a4_op;
/* The rows that have a price of their own. DIVMOD has three, any other operation one. */
typedef enum { A4_ONE,A4_ZERO_DIVISOR,A4_SHORT,A4_FUNDED } a4_row;
/* The widths that the result can have, as the two headers tell: {lo,hi}, all of lo..hi, or 1 and all of lo..hi. */
typedef enum { A4_PAIR,A4_INTERVAL,A4_POINT_INTERVAL } a4_form;
/* A price; or the proof that it exceeds the grant (SHL alone); or a price that this build cannot hold, which is a build limit and no cut. */
typedef enum { A4_QUOTED,A4_CERTIFIED,A4_CAPACITY } a4_quoted;
typedef struct {
    a4_row row;
    size_t a,b,m,p,R,T,gamma,w;
    size_t c;          /* the construction, if the quote knows it and checks both parts at once. Else 0 */
    a4_form form;      /* of the widths, if c==0 */
    size_t lo,hi;
} a4_quote;

/* The digits of an operand that a pass has used, as a range in the order of use. The caller writes it into the record. */
typedef enum { A4_COLUMN,A4_DIVIDEND,A4_DIVISOR,A4_AMOUNT,A4_ZERO_TEST } a4_sweep;
void a4_reads(void *ctx,unsigned position,size_t first,size_t last,a4_sweep sweep);

/* a and b are the widths of the operands in order. zero: the divisor is the number zero. grant: the binary width of the work that is left,
   which only SHL asks for. No digit of an operand is an argument, so a quote cannot read one. */
a4_quoted a4_price(a4_op op,size_t a,size_t b,bool zero,size_t grant,a4_quote *q);

/* The passes under the work hold. Each gives the exact width of the result and writes nothing but scratch. */
size_t nat_size_mul(const m1_nat *x,const m1_nat *y,const a4_quote *q,void *ctx);
size_t nat_size_bits(a4_op op,const m1_nat *x,const m1_nat *y,const a4_quote *q,void *ctx);
/* A shift, once its amount has been read. zero: the result is the number zero and no digit of x goes into it. */
typedef struct { size_t width,amount; bool zero; } a4_shift;
a4_shift nat_size_shl(const m1_nat *x,const m1_nat *n,const a4_quote *q,void *ctx);
a4_shift nat_size_shr(const m1_nat *n,const a4_quote *q,void *ctx);
/* scratch has as many words as y. For the row A4_FUNDED only. The construction is 3 and the two widths. */
void nat_size_divmod(const m1_nat *x,const m1_nat *y,const a4_quote *q,uint32_t *scratch,void *ctx,size_t *quotient,size_t *remainder);

/* The emission under the full hold. Each destination comes from a1_reserve with the exact width, so its words are its own and zero.
   false: the destination has not the words of the result, a fault of the caller. */
bool nat_mul(m1_nat *z,const m1_nat *x,const m1_nat *y);
bool nat_bits(a4_op op,m1_nat *z,const m1_nat *x,const m1_nat *y);
bool nat_shl(m1_nat *z,const m1_nat *x,const a4_shift *shift);
bool nat_shr(m1_nat *z,const m1_nat *x,const a4_shift *shift);
/* scratch as above for the row A4_FUNDED, NULL for A4_SHORT. The zero divisor makes no number and has no function. */
bool nat_divmod(m1_nat *quotient,m1_nat *remainder,const m1_nat *x,const m1_nat *y,uint32_t *scratch);
#endif
