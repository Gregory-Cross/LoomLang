/* The static helpers of a1_runtime.c, reached by including the unchanged unit. */
#include "m1_runtime.c"
#include "nat_driver.h"
size_t t_clamped(const char *s) { return clamped(s); }
size_t t_bits(size_t n) { return bits(n); }
bool t_order_quote(size_t a,size_t b,a1_quote *q) { return order_quote(a,b,q); }
int t_by_length(const char *a,const char *b) { return by_length(a,b); }
bool t_read_bits(m1_nat *n,const char *digits) { m1_natural_entry e={.key="k",.bits=digits}; return read_natural(n,&e); }
