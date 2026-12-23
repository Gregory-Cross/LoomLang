#include <stdbool.h>
#include <stddef.h>
#include "a1_nat.h"
size_t t_clamped(const char *);
size_t t_bits(size_t);
bool t_order_quote(size_t,size_t,a1_quote *);
int t_by_length(const char *,const char *);
bool t_read_bits(m1_nat *,const char *);
char *t_remaining(const char *,size_t,size_t *,const char **);
char *t_integer(size_t,size_t *);
bool t_binary(const char *,const char *);
bool a1_at_least(const char *,size_t);
size_t a1_short(const char *,size_t);
