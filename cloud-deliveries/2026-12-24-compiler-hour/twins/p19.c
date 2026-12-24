/* Twin of 19-primes-below, the program for edition 4: the whole list is one long number.
   n, p and the shifts are 64-bit numbers, the lists are long. */
#ifndef REC
#define _GNU_SOURCE
#include "bignum.h"
#include "twin.h"

typedef struct { u64 n; bn one, four; } input;

#define REC 0
#include "p19.c"
#undef REC
#define REC 1
#include "p19.c"

static void *convert(val *v) {
    input *x = calloc(1, sizeof *x);
    x->n = num(v);
    bn_set_u64(&x->one, 1); bn_set_u64(&x->four, 4);
    return x;
}
int main(int argc, char **argv) { return twin_main(argc, argv, convert, run_0, run_1); }

#else

static inline void F(shl)(bn *r, const bn *a, u64 k) { bn_shl(r, a, k); if (REC) logn("shl ", a, 0, k, r, 0); }
static inline void F(and)(bn *r, const bn *a, const bn *b) { bn_and(r, a, b); if (REC) logn("and ", a, b, 0, r, 0); }

static void F(repeat)(bn *v, u64 span, u64 n) {                         /* the result is left in v */
    static bn t, s;
    while (LT(span, n)) {
        F(shl)(&t, v, span);
        bn_or(&s, v, &t);
        if (REC) logn("or ", v, &t, 0, &s, 0);
        bn_swap(v, &s);
        span = ADD(span, span);
    }
}
static void F(strike)(u64 p, u64 sq, u64 n, bn *a, const input *x) {    /* the result is left in a */
    static bn m, t, u;
    u64 rest = SUB(n, sq);
    bn_set(&m, &x->one);
    F(repeat)(&m, p, rest);
    F(shl)(&t, &m, sq);
    F(and)(&u, a, &t);
    bn_xor(&t, a, &u);
    if (REC) logn("xor ", a, &u, 0, &t, 0);
    bn_swap(a, &t);
}
static void F(sieve)(u64 p, u64 n, bn *a, const input *x) {
    static bn t, u;
    for (;;) {
        u64 sq = MUL(p, p);
        if (!LT(sq, n)) return;
        u64 q = ADD(p, 1);
        F(shl)(&t, &x->one, p);
        F(and)(&u, a, &t);
        int c = bn_is0(&u);
        if (REC) logbc(&u, 0, 0, !c);
        if (!c) F(strike)(p, sq, n, a, x);
        p = q;
    }
}
static void F(fold)(bn *a, u64 h, u64 n, const input *x) {
    static bn m, t, u;
    while (LT(h, n)) {
        F(shl)(&t, &x->one, h);
        bn_sub(&m, &t, &x->one);
        if (REC) logn("sub ", &t, &x->one, 0, &m, 0);
        F(repeat)(&m, ADD(h, h), n);
        F(and)(&t, a, &m);
        bn_shr(&u, a, h);
        if (REC) logn("shr ", a, 0, h, &u, 0);
        static bn w;
        F(and)(&w, &u, &m);
        bn_add(a, &t, &w);
        if (REC) logn("add ", &t, &w, 0, a, 0);
        h = ADD(h, h);
    }
}
static answer F(run)(void *p) {
    const input *x = p;
    static bn t, a;
    if (!GT(x->n, 2)) return (answer){0, 0, 0};
    F(shl)(&t, &x->one, x->n);
    bn_sub(&a, &t, &x->four);
    if (REC) logn("sub ", &t, &x->four, 0, &a, 0);
    F(sieve)(2, x->n, &a, x);
    F(fold)(&a, 1, x->n, x);
    if (a.n > 2) die("the answer is too long for this twin");
    return (answer){0, 0, a.n == 0 ? 0 : a.n == 1 ? a.d[0] : (u64)a.d[1] << 32 | a.d[0]};
}
#endif
