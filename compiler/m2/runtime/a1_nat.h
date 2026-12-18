#ifndef LOOM_A1_NAT_H
#define LOOM_A1_NAT_H
#include "m1_nat.h"

void a1_bit(void *,unsigned,size_t,unsigned);
typedef struct { size_t a,b,m,p,R,T,w,lo,hi; bool interval; } a1_quote;
bool a1_price(bool add, size_t a, size_t b, a1_quote *q);
int nat_compare(const m1_nat *, const m1_nat *);
size_t nat_size_add(const m1_nat *, const m1_nat *, const a1_quote *, void *);
size_t nat_size_sub(const m1_nat *, const m1_nat *, const a1_quote *, void *);
bool nat_add(m1_nat *, const m1_nat *, const m1_nat *);
bool nat_sub_floor(m1_nat *, const m1_nat *, const m1_nat *);
bool a1_space(size_t bits, size_t *count);
bool a1_reserve(m1_nat *, size_t bits);
#endif
