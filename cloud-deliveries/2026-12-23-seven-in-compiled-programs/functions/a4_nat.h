#ifndef LOOM_A4_NAT_H
#define LOOM_A4_NAT_H
#include "a1_nat.h"

typedef enum { A4_MUL,A4_DIVMOD,A4_SHL,A4_SHR,A4_AND,A4_OR,A4_XOR } a4_op;
/* The rows that have a price of their own. DIVMOD has three, any other operation one. */
typedef enum { A4_ONE,A4_ZERO_DIVISOR,A4_SHORT,A4_FUNDED } a4_row;
/* A set that holds every width of the result which the two headers allow: {lo,hi}, all of lo..hi, or 1 and all of lo..hi. For a division it is
   the construction that is meant, 3 and the two widths. The set is a safe enclosure. It can hold numbers that never occur: for the row A4_FUNDED
   it is 5..R, and at the widths (3,2) no division gives 7. */
typedef enum { A4_PAIR,A4_INTERVAL,A4_POINT_INTERVAL } a4_form;
/* A price; or the proof that it exceeds the grant (SHL alone); or widths beyond the limits of this build, named below, which is no cut. */
typedef enum { A4_QUOTED,A4_CERTIFIED,A4_CAPACITY } a4_quoted;
typedef struct {
    a4_row row;
    size_t a,b,m,p,R,T,gamma,w;
    size_t c;          /* the construction, if the quote knows it and checks both parts at once. Else 0 */
    a4_form form;      /* of the widths, if c==0 */
    size_t lo,hi;
} a4_quote;

/* The digits of an operand that a pass uses, as a range first..last in the order of the priced schedule, which goes digit by digit. The functions
   here take whole words in an order of their own. No word is taken that has no digit in a range of the same pass. Both passes report, and the
   caller writes the ranges into the record. An emission reports only when it succeeds. With a, b the widths of the operands and c that of the result:
     MUL           size (1,0,a-1,COLUMN) (2,0,b-1,COLUMN); emission (1,0,min(a,c)-1,COLUMN) (2,0,min(b,c)-1,COLUMN), the same unless a factor is 0
     A4_FUNDED     both passes (1,a-1,0,DIVIDEND) (2,b-1,0,COMPARE), and (2,0,b-1,SUBTRACT) if the quotient is not 0
     A4_SHORT      no size pass; emission (1,a-1,0,REMAINDER)
     SHL           size (2,b-1,0,AMOUNT), and (1,0,0,ZERO_TEST) if a = 1; emission (1,0,a-1,COPY), nothing if x = 0
     SHR           size (2,b-1,0,AMOUNT), nothing if b > bits(a), as then there is no size pass; emission (1,n,a-1,COPY) if n < a, else nothing
     AND, OR, XOR  size, with e = min(a,b) for AND, else max(a,b): (k,min(e,width k)-1,c-1,COLUMN) for each operand k with min(e,width k) >= c;
                   emission (k,0,min(c,width k)-1,COLUMN) for k = 1, 2 */
typedef enum { A4_COLUMN,A4_DIVIDEND,A4_COMPARE,A4_SUBTRACT,A4_REMAINDER,A4_AMOUNT,A4_ZERO_TEST,A4_COPY } a4_sweep;
void a4_reads(void *ctx,unsigned position,size_t first,size_t last,a4_sweep sweep);

/* a and b are the widths of the operands in order. zero: the divisor is the number 0. It comes from the mark that was recorded with the number when
   it was formed or admitted, not from its name and not from its digits here. grant: the binary width of the work that is left, at least 1, which only
   SHL asks for. No digit of an operand is an argument, so a quote cannot read one.

   The limits of this build, which are its own choice. With M = SIZE_MAX and D its binary width (64 or 32), all quotients rounded down, the answer is
   A4_CAPACITY exactly if a or b is 0, which no number has, or
     MUL                     max(a,b) > M/64  or  ab > M/4
     DIVMOD, zero divisor    max(a,b) > M/64
     DIVMOD, a < b           max(a,b) > M/64
     DIVMOD, a >= b          max(a,b) > M/64  or  (a-b+1)(b+1) > M/8
     SHL                     max(a,b) > M/64  or  b > D-2, but first: A4_CERTIFIED, whatever a, if b >= grant+2
     SHR                     max(a,b) > M/64
     AND, OR, XOR            max(a,b) > M/64
   M/64 is 2^58-1 digits for D = 64 and 2^26-1 digits (8 MiB) for D = 32. */
a4_quoted a4_price(a4_op op,size_t a,size_t b,bool zero,size_t grant,a4_quote *q);

/* The passes under the work hold. Each gives the exact width of the result and writes nothing but scratch. */
size_t nat_size_mul(const m1_nat *x,const m1_nat *y,const a4_quote *q,void *ctx);
size_t nat_size_bits(a4_op op,const m1_nat *x,const m1_nat *y,const a4_quote *q,void *ctx);
/* A shift, once its amount has been read. zero: the result is the number zero and no digit of x goes into it. */
typedef struct { size_t width,amount; bool zero; } a4_shift;
a4_shift nat_size_shl(const m1_nat *x,const m1_nat *n,const a4_quote *q,void *ctx);
a4_shift nat_size_shr(const m1_nat *n,const a4_quote *q,void *ctx);
/* scratch has as many words as y and is not NULL. For the row A4_FUNDED only. The construction is 3 and the two widths. */
void nat_size_divmod(const m1_nat *x,const m1_nat *y,const a4_quote *q,uint32_t *scratch,void *ctx,size_t *quotient,size_t *remainder);

/* The emission under the full hold. Each destination comes from a1_reserve with the exact width, so its words are its own and zero.
   false: a fault of the caller, and the destination is not a result: it has not the words of the result, or see below. */
bool nat_mul(m1_nat *z,const m1_nat *x,const m1_nat *y,void *ctx);
/* c is what nat_size_bits gave. false too if the columns below c do not have the width c. Digits above column c-1 are not looked at, so a c that is
   too small can pass: only the size pass can tell it. */
bool nat_bits(a4_op op,m1_nat *z,const m1_nat *x,const m1_nat *y,size_t c,void *ctx);
bool nat_shl(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx);
bool nat_shr(m1_nat *z,const m1_nat *x,const a4_shift *shift,void *ctx);
/* A4_SHORT ignores scratch. A4_FUNDED needs it, as above, and answers false if it is NULL. false too for any other row (the zero divisor makes no
   number) and for a row that is not that of the operands. */
bool nat_divmod(a4_row row,m1_nat *quotient,m1_nat *remainder,const m1_nat *x,const m1_nat *y,uint32_t *scratch,void *ctx);
#endif
