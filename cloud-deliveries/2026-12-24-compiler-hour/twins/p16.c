/* Twin of 16-proth-prime. The conditions of `check` and `gate` are all computed and joined with &, as in Loom.
   e and the length of the input are 64-bit numbers, all others are long. */
#ifndef REC
#define _GNU_SOURCE
#include "bignum.h"
#include "twin.h"

typedef struct { u64 len, e; bn x[4], one, zero; } input;           /* n, k, e, a */

#define REC 0
#include "p16.c"
#undef REC
#define REC 1
#include "p16.c"

static void *convert(val *v) {
    input *x = calloc(1, sizeof *x);
    x->len = want(v, 'T')->n;
    if (x->len != 4) die("this twin takes only an input of four numbers");
    for (int i = 0; i < 4; i++) bn_read(&x->x[i], want(v->f[i], 'N')->dec);
    x->e = num(v->f[2]);
    if (x->e > 100000000) die("e is too large for this twin");
    bn_set_u64(&x->one, 1); bn_set_u64(&x->zero, 0);
    return x;
}
int main(int argc, char **argv) { return twin_main(argc, argv, convert, run_0, run_1); }

#else

static inline int F(cmp)(const bn *a, const bn *b) { int c = bn_cmp(a, b); if (REC) logbc(a, b, 0, c); return c; }

/* r = a * b mod n; t and q are work space */
static void F(mmul)(bn *r, const bn *a, const bn *b, const bn *n) {
    static bn t, q, s;
    bn_mul(&t, a, b);
    if (REC) logn("mul ", a, b, 0, &t, 0);
    bn_divmod(&q, &s, &t, n);
    if (REC) logn("divmod ", &t, n, 0, &q, &s);
    bn_swap(r, &s);
}
static void F(powbin)(bn *r, bn *a, bn *e, const bn *n, const input *x) {      /* the result is left in r */
    static bn half, bit, a2;
    for (;;) {
        if (F(cmp)(e, &x->zero) <= 0) return;
        if (F(cmp)(e, &x->one) == 0) { F(mmul)(r, r, a, n); return; }
        bn_shr(&half, e, 1);
        if (REC) logn("shr ", e, 0, 1, &half, 0);
        bn_and(&bit, e, &x->one);
        if (REC) logn("and ", e, &x->one, 0, &bit, 0);
        int odd = F(cmp)(&bit, &x->zero) > 0;
        F(mmul)(&a2, a, a, n);
        if (odd) F(mmul)(r, r, a, n);
        bn_swap(a, &a2);
        bn_swap(e, &half);
    }
}
static int F(strong)(const bn *n, const bn *a, const input *x) {
    static bn m, e, b, r;
    bn_sub(&m, n, &x->one);
    if (REC) logn("sub ", n, &x->one, 0, &m, 0);
    bn_shr(&e, &m, 1);
    if (REC) logn("shr ", &m, 0, 1, &e, 0);
    bn_set(&b, a);
    bn_set(&r, &x->one);
    F(powbin)(&r, &b, &e, n, x);
    bn_sub(&m, n, &x->one);
    if (REC) logn("sub ", n, &x->one, 0, &m, 0);
    return F(cmp)(&r, &m) == 0;
}
static int F(gate)(const bn *n, const bn *k, const bn *e, const bn *a, const bn *P, const input *x) {
    static bn t;
    int c1 = F(cmp)(&x->zero, e) < 0;
    int c2 = F(cmp)(&x->zero, k) < 0;
    bn_and(&t, k, &x->one);
    if (REC) logn("and ", k, &x->one, 0, &t, 0);
    int c3 = F(cmp)(&t, &x->one) == 0;
    int c4 = F(cmp)(k, P) < 0;
    static bn u;
    bn_mul(&u, k, P);
    if (REC) logn("mul ", k, P, 0, &u, 0);
    bn_add(&t, &u, &x->one);
    if (REC) logn("add ", &u, &x->one, 0, &t, 0);
    int c5 = F(cmp)(n, &t) == 0;
    int c6 = F(cmp)(&x->zero, a) < 0;
    int c7 = F(cmp)(a, n) < 0;
    int all = (int)AND(c1, AND(c2, AND(c3, AND(c4, AND(c5, AND(c6, c7))))));
    return all ? F(strong)(n, a, x) : 0;
}
static answer F(run)(void *p) {
    const input *x = p;
    static bn P;
    int c0 = EQ(x->len, 4);
    int c1 = F(cmp)(&x->x[0], &x->x[0]) == 0, c2 = F(cmp)(&x->x[1], &x->x[1]) == 0;
    int c3 = F(cmp)(&x->x[2], &x->x[2]) == 0, c4 = F(cmp)(&x->x[3], &x->x[3]) == 0;
    if (!AND(c0, AND(c1, AND(c2, AND(c3, c4))))) return (answer){0, 0, 0};
    bn_shl(&P, &x->one, x->e);
    if (REC) logn("shl ", &x->one, 0, x->e, &P, 0);
    return (answer){0, 0, (u64)F(gate)(&x->x[0], &x->x[1], &x->x[2], &x->x[3], &P, x)};
}
#endif
