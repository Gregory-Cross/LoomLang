#ifndef LOOM_M1_NAT_H
#define LOOM_M1_NAT_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

/* Each initialized natural owns its limbs. Initialize empty destinations to {0}. */
typedef struct { size_t count; uint32_t *limbs; } m1_nat;
typedef enum { NAT_OK, NAT_INVALID, NAT_LIMIT, NAT_NOMEM } m1_num;

m1_num m1_nat_parse(m1_nat *out, const char *decimal);
m1_num m1_nat_copy(m1_nat *out, const m1_nat *in);
m1_num m1_nat_predecessor(m1_nat *out, const m1_nat *in);
m1_num m1_nat_width(const m1_nat *n, size_t *out);
m1_num m1_nat_decimal(const m1_nat *n, char **out);
bool m1_nat_zero(const m1_nat *n);
bool m1_nat_equal(const m1_nat *a, const m1_nat *b);
bool m1_nat_matches(const m1_nat *n, size_t value);
void m1_nat_clear(m1_nat *n);
#endif
