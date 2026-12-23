#include "m1_nat.h"

#include <stdlib.h>
#include <string.h>

void m1_nat_clear(m1_nat *n) {
    free(n->limbs);
    *n = (m1_nat){0};
}

static void trim(m1_nat *n) {
    while (n->count > 1 && n->limbs[n->count - 1] == 0) --n->count;
}

static m1_num allocate(m1_nat *n, size_t capacity) {
    if (!capacity || capacity > (size_t)PTRDIFF_MAX / sizeof *n->limbs) return NAT_LIMIT;
    n->limbs = calloc(capacity, sizeof *n->limbs);
    if (!n->limbs) return NAT_NOMEM;
    n->count = 1;
    return NAT_OK;
}

/* The digits that one pass over the limbs takes, and ten to that power. */
#define GROUP_DIGITS 9
#define GROUP UINT32_C(1000000000)

m1_num m1_nat_parse(m1_nat *out, const char *decimal) {
    if (!decimal || !*decimal || (decimal[0] == '0' && decimal[1])) return NAT_INVALID;
    size_t length = strlen(decimal);
    for (size_t i = 0; i < length; ++i)
        if (decimal[i] < '0' || decimal[i] > '9') return NAT_INVALID;
    /* Each pass takes nine digits, the first one to nine. Each carry is below GROUP: the digits are, and
       limb * GROUP + carry <= (2^32 - 1) * GROUP + GROUP - 1 = 2^32 * GROUP - 1, which is below 2^64.
       GROUP is below 2^32, so the first pass fills one limb and each later pass adds at most one. */
    m1_nat n = {0};
    m1_num status = allocate(&n, 1 + (length - 1) / GROUP_DIGITS);
    if (status != NAT_OK) return status;
    for (size_t i = 0; i < length;) {
        size_t end = i + (length - i - 1) % GROUP_DIGITS + 1;
        uint64_t carry = 0;
        for (; i < end; ++i) carry = carry * 10 + (unsigned)(decimal[i] - '0');
        for (size_t j = 0; j < n.count; ++j) {
            uint64_t v = (uint64_t)n.limbs[j] * GROUP + carry;
            n.limbs[j] = (uint32_t)v;
            carry = v >> 32;
        }
        if (carry) n.limbs[n.count++] = (uint32_t)carry;
    }
    *out = n;
    return NAT_OK;
}

m1_num m1_nat_copy(m1_nat *out, const m1_nat *in) {
    m1_nat copy = {0};
    m1_num status = allocate(&copy, in->count);
    if (status != NAT_OK) return status;
    memcpy(copy.limbs, in->limbs, in->count * sizeof *copy.limbs);
    copy.count = in->count;
    *out = copy;
    return NAT_OK;
}

bool m1_nat_zero(const m1_nat *n) {
    return n->count == 1 && n->limbs[0] == 0;
}

bool m1_nat_equal(const m1_nat *a, const m1_nat *b) {
    return a->count == b->count &&
           memcmp(a->limbs, b->limbs, a->count * sizeof *a->limbs) == 0;
}

bool m1_nat_matches(const m1_nat *n, size_t value) {
    uintmax_t v = value;
    for (size_t i = 0; i < n->count; ++i) {
        if (n->limbs[i] != (uint32_t)v) return false;
        v >>= 32;
    }
    return v == 0;
}

m1_num m1_nat_predecessor(m1_nat *out, const m1_nat *in) {
    if (m1_nat_zero(in)) return NAT_INVALID;
    m1_num status = m1_nat_copy(out, in);
    if (status != NAT_OK) return status;
    size_t i = 0;
    while (out->limbs[i] == 0) out->limbs[i++] = UINT32_MAX;
    --out->limbs[i];
    trim(out);
    return NAT_OK;
}

m1_num m1_nat_width(const m1_nat *n, size_t *out) {
    uint32_t high = n->limbs[n->count - 1];
    size_t bits = 1;
    while ((high >>= 1) != 0) ++bits;
    if (n->count - 1 > (SIZE_MAX - bits) / 32) return NAT_LIMIT;
    *out = (n->count - 1) * 32 + bits;
    return NAT_OK;
}

m1_num m1_nat_decimal(const m1_nat *n, char **out) {
    if (n->count > ((size_t)PTRDIFF_MAX - 1) / 10) return NAT_LIMIT;
    char *s = malloc(10 * n->count + 1);
    if (!s) return NAT_NOMEM;
    m1_nat tmp = {0};
    m1_num status = m1_nat_copy(&tmp, n);
    if (status != NAT_OK) { free(s); return status; }
    /* rem < GROUP, so v < 2^32 * GROUP and each quotient fits its limb. Every group but the highest has its nine digits,
       and the highest starts with a digit above zero unless the number is zero. So s gets the digits of the number and
       no others: at most ten for each limb, since 2^32 < 10^10. */
    size_t length = 0;
    bool more;
    do {
        uint64_t rem = 0;
        for (size_t i = tmp.count; i-- > 0;) {
            uint64_t v = (rem << 32) | tmp.limbs[i];
            tmp.limbs[i] = (uint32_t)(v / GROUP);
            rem = v % GROUP;
        }
        trim(&tmp);
        more = !m1_nat_zero(&tmp);
        size_t digits = 0;
        do {
            s[length++] = (char)('0' + rem % 10);
            rem /= 10;
        } while (++digits < GROUP_DIGITS && (more || rem));
    } while (more);
    m1_nat_clear(&tmp);
    for (size_t i = 0; i < length / 2; ++i) {
        char c = s[i]; s[i] = s[length - 1 - i]; s[length - 1 - i] = c;
    }
    s[length] = '\0';
    *out = s;
    return NAT_OK;
}
