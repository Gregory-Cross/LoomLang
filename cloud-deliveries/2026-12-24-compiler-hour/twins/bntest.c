/* Only for check.py: reads lines `op a b`, writes the results that bignum.h gives, also with the result in an operand. */
#include "bignum.h"
int main(void) {
    static char op[8], s[2][20000];
    bn a = {0}, b = {0}, r = {0}, q = {0}, x = {0}, y = {0};
    while (scanf("%7s %19999s %19999s", op, s[0], s[1]) == 3) {
        bn_read(&a, s[0]); bn_read(&b, s[1]);
        bn_set(&x, &a); bn_set(&y, &b);
        unsigned long long k = strtoull(s[1], 0, 10);
#define DO(name) if (!strcmp(op, #name)) { bn_##name(&r, &a, &b); bn_##name(&x, &x, &b); bn_##name(&y, &a, &y); if (bn_cmp(&r, &x) || bn_cmp(&r, &y)) puts("ALIAS"); }
#define SH(name) if (!strcmp(op, #name)) { bn_##name(&r, &a, k); bn_##name(&x, &x, k); if (bn_cmp(&r, &x)) puts("ALIAS"); }
        DO(add) DO(sub) DO(and) DO(or) DO(xor) SH(shl) SH(shr)
        if (!strcmp(op, "mul")) bn_mul(&r, &a, &b);
        if (!strcmp(op, "divmod")) { bn_divmod(&q, &r, &a, &b); bn_write(stdout, &q); putchar(' '); }
        if (!strcmp(op, "compare")) bn_set_u64(&r, (uint64_t)(1 + bn_cmp(&a, &b)));
        bn_write(stdout, &r); putchar('\n');
    }
    return 0;
}
