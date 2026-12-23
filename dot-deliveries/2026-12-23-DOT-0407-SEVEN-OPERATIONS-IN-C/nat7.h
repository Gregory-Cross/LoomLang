#ifndef DOT_NAT7_H
#define DOT_NAT7_H
#include "m1_nat.h"
/* Valid canonical inputs, distinct empty destinations; false leaves them empty.
   Caller is responsible for semantic WorkHold and construction authorization.
   These are ordinary pure numerical helpers, not integrated purchase stages. */
bool n7_mul(m1_nat*,const m1_nat*,const m1_nat*);
bool n7_divmod(m1_nat*,m1_nat*,const m1_nat*,const m1_nat*);
bool n7_and(m1_nat*,const m1_nat*,const m1_nat*);
bool n7_or(m1_nat*,const m1_nat*,const m1_nat*);
bool n7_xor(m1_nat*,const m1_nat*,const m1_nat*);
bool n7_shl(m1_nat*,const m1_nat*,const m1_nat*);
bool n7_shr(m1_nat*,const m1_nat*,const m1_nat*);
#endif
