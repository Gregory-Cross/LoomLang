/* Twin of 18-sorting-network. The wires are a linked list of long numbers; as in Loom, `put` copies the links
   before the changed one and leaves the old list as it is. Links and numbers of a repetition are reused by the next. */
#ifndef REC
#define _GNU_SOURCE
#include "bignum.h"
#include "twin.h"

typedef struct { u64 len, i, j; } comparator;
typedef struct { u64 len, n, s; comparator *net; } input;
typedef struct wire { const bn *row; struct wire *next; } wire;

/* links and numbers that live until the end of a repetition */
static struct { wire **at; size_t have, used; } W;
static struct { bn **at; size_t have, used; } B;
static wire *new_wire(const bn *row, wire *next) {
    if (W.used == W.have) {
        W.at = realloc(W.at, (W.have = 2 * W.have + 64) * sizeof *W.at);
        for (size_t i = W.used; i < W.have; i++) W.at[i] = malloc(sizeof(wire));
    }
    wire *w = W.at[W.used++];
    w->row = row; w->next = next;
    return w;
}
static bn *new_bn(void) {
    if (B.used == B.have) {
        B.at = realloc(B.at, (B.have = 2 * B.have + 64) * sizeof *B.at);
        for (size_t i = B.used; i < B.have; i++) B.at[i] = calloc(1, sizeof(bn));
    }
    return B.at[B.used++];
}

#define REC 0
#include "p18.c"
#undef REC
#define REC 1
#include "p18.c"

static void *convert(val *v) {
    input *x = calloc(1, sizeof *x);
    x->len = want(v, 'T')->n;
    if (x->len != 2) return x;
    x->n = num(v->f[0]);
    val *t = want(v->f[1], 'T');
    x->s = t->n; x->net = calloc(t->n + 1, sizeof(comparator));
    for (u64 i = 0; i < t->n; i++) {
        val *c = want(t->f[i], 'T');
        x->net[i].len = c->n;
        if (c->n == 2) { x->net[i].i = num(c->f[0]); x->net[i].j = num(c->f[1]); }
    }
    return x;
}
int main(int argc, char **argv) { return twin_main(argc, argv, convert, run_0, run_1); }

#else

static void F(repeat)(bn *v, u64 span, u64 N) {                         /* the result is left in v */
    static bn t, s;
    while (LT(span, N)) {
        bn_shl(&t, v, span);
        if (REC) logn("shl ", v, 0, span, &t, 0);
        bn_or(&s, v, &t);
        if (REC) logn("or ", v, &t, 0, &s, 0);
        bn_swap(v, &s);
        span = ADD(span, span);
    }
}
/* r = 2^h - 1 */
static void F(ones)(bn *r, u64 h) {
    static bn one, t;
    bn_set_u64(&one, 1);
    bn_shl(&t, &one, h);
    if (REC) logn("shl ", &one, 0, h, &t, 0);
    bn_sub(r, &t, &one);
    if (REC) logn("sub ", &t, &one, 0, r, 0);
}
static bn *F(column)(u64 h, u64 N) {
    bn *r = new_bn();
    static bn t;
    F(ones)(&t, h);
    bn_shl(r, &t, h);
    if (REC) logn("shl ", &t, 0, h, r, 0);
    F(repeat)(r, ADD(h, h), N);
    return r;
}
static wire *F(build)(u64 n, u64 N, wire *cols) {
    for (;;) {
        if (EQ(n, 0)) return cols;
        n = SUB(n, 1);
        cols = new_wire(F(column)(SHL(1, n), N), cols);
    }
}
static const bn *F(at)(const wire *cols, u64 i) {
    for (;;) {
        if (EQ(i, 0)) return cols->row;
        cols = cols->next;
        i = SUB(i, 1);
    }
}
static wire *F(put)(const wire *cols, u64 i, const bn *v) {
    if (EQ(i, 0)) return new_wire(v, cols->next);
    return new_wire(cols->row, F(put)(cols->next, SUB(i, 1), v));
}
static wire *F(step)(const wire *cols, u64 i, u64 j) {
    const bn *a = F(at)(cols, i), *b = F(at)(cols, j);
    bn *lo = new_bn(), *hi = new_bn();
    bn_and(lo, a, b);
    if (REC) logn("and ", a, b, 0, lo, 0);
    wire *w = F(put)(cols, i, lo);
    bn_or(hi, a, b);
    if (REC) logn("or ", a, b, 0, hi, 0);
    return F(put)(w, j, hi);
}
static int F(valid)(u64 n, const comparator *net, u64 s, u64 k) {
    for (;;) {
        if (EQ(k, s)) return 1;
        const comparator *c = &net[k];
        if (!EQ(c->len, 2)) return 0;
        if (!LT(c->i, c->j)) return 0;
        if (!LT(c->j, n)) return 0;
        k = ADD(k, 1);
    }
}
static wire *F(apply)(wire *cols, const comparator *net, u64 s, u64 k) {
    for (;;) {
        if (EQ(k, s)) return cols;
        cols = F(step)(cols, net[k].i, net[k].j);
        k = ADD(k, 1);
    }
}
static void F(bad)(const wire *cols, u64 n, const bn *mask, bn *v) {    /* the result is left in v */
    static bn t, u, w;
    for (;;) {
        if (LT(n, 2)) return;
        const bn *a = cols->row, *b = cols->next->row;
        cols = cols->next;
        n = SUB(n, 1);
        bn_xor(&t, mask, b);
        if (REC) logn("xor ", mask, b, 0, &t, 0);
        bn_and(&u, a, &t);
        if (REC) logn("and ", a, &t, 0, &u, 0);
        bn_or(&w, v, &u);
        if (REC) logn("or ", v, &u, 0, &w, 0);
        bn_swap(v, &w);
    }
}
static u64 F(find)(bn *mask, u64 span, u64 lo) {                        /* uses mask up */
    static bn m, low;
    for (;;) {
        if (EQ(span, 1)) return lo;
        u64 half = SHR(span, 1);
        F(ones)(&m, half);
        bn_and(&low, mask, &m);
        if (REC) logn("and ", mask, &m, 0, &low, 0);
        int c = bn_is0(&low);
        if (REC) logbc(&low, 0, 0, !c);
        if (c) {
            bn_shr(&low, mask, half);
            if (REC) logn("shr ", mask, 0, half, &low, 0);
            lo = ADD(lo, half);
        }
        bn_swap(mask, &low);
        span = half;
    }
}
static answer F(sorts)(u64 n, const comparator *net, u64 s) {
    static bn mask, v;
    if (n > 34) die("too many wires for this twin");
    u64 N = SHL(1, n);
    wire *cols = F(apply)(F(build)(n, N, 0), net, s, 0);
    F(ones)(&mask, N);
    bn_set_u64(&v, 0);
    F(bad)(cols, n, &mask, &v);
    int c = bn_is0(&v);
    if (REC) logbc(&v, 0, 0, !c);
    if (c) return (answer){"sorting.0", 0, 0};
    return (answer){"sorting.1", 1, F(find)(&v, N, 0)};
}
static answer F(run)(void *p) {
    const input *x = p;
    const answer no = {"truth.0", 0, 0};
    W.used = B.used = 0;
    if (!EQ(x->len, 2)) return no;
    if (!EQ(x->n, x->n)) return no;
    if (!EQ(x->s, x->s)) return no;
    if (!F(valid)(x->n, x->net, x->s, 0)) return no;
    return F(sorts)(x->n, x->net, x->s);
}
#endif
