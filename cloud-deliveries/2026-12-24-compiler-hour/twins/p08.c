/* Twin of 08-prime-proof-tree. Edition 3 has no product: products and powers go by doubling, as there.
   Numbers are 64 bits long; a longer sum ends the run. */
#ifndef REC
#define _GNU_SOURCE
#include "twin.h"

typedef struct cert { int kind; u64 len, g, count; struct row *fs; } cert;     /* kind 0: leaf */
typedef struct row { u64 len, q, k, t; cert c; } row;
typedef struct { u64 len, n; int claim; cert proof; u64 clen, a, b; } input;
typedef struct { u64 rest, v; } two;

#define REC 0
#include "p08.c"
#undef REC
#define REC 1
#include "p08.c"

static cert get_cert(val *v) {
    cert c = {0};
    want(v, 'C'); c.kind = (int)v->n;
    val *t = want(v->f[0], 'T'); c.len = t->n;
    if (c.kind && c.len == 2) {
        c.g = num(t->f[0]);
        val *fs = want(t->f[1], 'T');
        c.count = fs->n; c.fs = calloc(fs->n + 1, sizeof(row));
        for (u64 i = 0; i < fs->n; i++) {
            val *r = want(fs->f[i], 'T'); row *o = &c.fs[i];
            o->len = r->n;
            if (r->n == 4) { o->q = num(r->f[0]); o->k = num(r->f[1]); o->t = num(r->f[2]); o->c = get_cert(r->f[3]); }
        }
    }
    return c;
}
static void *convert(val *v) {
    input *x = calloc(1, sizeof *x);
    x->len = want(v, 'T')->n;
    if (x->len == 2) {
        x->n = num(v->f[0]); x->claim = (int)want(v->f[1], 'C')->n;
        if (!x->claim) x->proof = get_cert(v->f[1]->f[0]);
        else {
            val *t = want(v->f[1]->f[0], 'T'); x->clen = t->n;
            if (x->claim == 1 && t->n == 2) { x->a = num(t->f[0]); x->b = num(t->f[1]); }
        }
    }
    return x;
}
int main(int argc, char **argv) { return twin_main(argc, argv, convert, run_0, run_1); }

#else

static int F(prime)(u64 n, const cert *c);

static u64 F(addmod)(u64 a, u64 b, u64 n) {
    u64 s = ADD(a, b);
    COMPARED(s, n);
    if (s < n) return s;
    if (s == n) return 0;
    return SUB(s, n);
}
static two F(mulstep)(u64 x, u64 y, u64 p) {
    u64 pp = ADD(p, p);
    if (GT(pp, y)) return (two){SUB(y, p), x};
    two r = F(mulstep)(ADD(x, x), y, pp);
    if (LT(r.rest, p)) return r;
    r.rest = SUB(r.rest, p);
    r.v = ADD(r.v, x);
    return r;
}
static u64 F(mul)(u64 a, u64 b) {
    if (EQ(a, 0)) return 0;
    if (EQ(b, 0)) return 0;
    if (EQ(a, 1)) return b;
    if (EQ(b, 1)) return a;
    if (LT(a, b)) return F(mulstep)(b, a, 1).v;
    return F(mulstep)(a, b, 1).v;
}
static two F(mmstep)(u64 x, u64 y, u64 p, u64 n) {
    u64 pp = ADD(p, p);
    if (GT(pp, y)) return (two){SUB(y, p), x};
    two r = F(mmstep)(F(addmod)(x, x, n), y, pp, n);
    if (LT(r.rest, p)) return r;
    r.rest = SUB(r.rest, p);
    r.v = F(addmod)(r.v, x, n);
    return r;
}
static u64 F(mmul)(u64 a, u64 b, u64 n) {
    if (EQ(a, 0)) return 0;
    if (EQ(b, 0)) return 0;
    if (EQ(a, 1)) return b;
    if (EQ(b, 1)) return a;
    if (LT(a, b)) return F(mmstep)(b, a, 1, n).v;
    return F(mmstep)(a, b, 1, n).v;
}
static two F(powstep)(u64 g, u64 e, u64 p, u64 n) {
    u64 pp = ADD(p, p);
    if (GT(pp, e)) return (two){SUB(e, p), g};
    two r = F(powstep)(F(mmul)(g, g, n), e, pp, n);
    if (LT(r.rest, p)) return r;
    r.rest = SUB(r.rest, p);
    r.v = F(mmul)(r.v, g, n);
    return r;
}
static u64 F(power)(u64 g, u64 e, u64 n) {
    if (EQ(e, 0)) return 1;
    if (EQ(e, 1)) return g;
    if (EQ(e, 2)) return F(mmul)(g, g, n);
    return F(powstep)(g, e, 1, n).v;
}
static u64 F(prod)(u64 lim, u64 acc, u64 q, u64 k) {
    for (;;) {
        if (EQ(k, 0)) return acc;
        acc = F(mul)(acc, q);
        if (GT(acc, lim)) return 0;
        k = SUB(k, 1);
    }
}
static int F(rows)(u64 n, u64 lim, u64 g, const row *fs, u64 i, u64 prev, u64 acc, u64 count) {
    for (;;) {
        COMPARED(i, count);
        if (i < count) {
            const row *r = &fs[i];
            if (!EQ(r->len, 4)) return 0;
            if (!GE(r->q, 0)) return 0;
            if (!GE(r->k, 0)) return 0;
            if (!GE(r->t, 0)) return 0;
            if (!GT(r->q, prev)) return 0;
            if (!LT(r->q, n)) return 0;
            if (!GT(r->k, 0)) return 0;
            if (!LE(r->k, lim)) return 0;
            if (!GT(r->t, 0)) return 0;
            if (!LE(r->t, lim)) return 0;
            if (!EQ(F(mul)(r->q, r->t), lim)) return 0;
            if (!F(prime)(r->q, &r->c)) return 0;
            if (EQ(F(power)(g, r->t, n), 1)) return 0;
            acc = F(prod)(lim, acc, r->q, r->k);
            if (!GT(acc, 0)) return 0;
            i = ADD(i, 1);
            prev = r->q;
        } else if (i == count) return EQ(acc, lim);
        else return 0;
    }
}
static int F(prime)(u64 n, const cert *c) {
    if (!GE(n, 0)) return 0;
    if (!GT(n, 1)) return 0;
    if (!c->kind) {
        if (!EQ(n, 2)) return 0;
        return EQ(c->len, 0);
    }
    if (!GT(n, 2)) return 0;
    if (!EQ(c->len, 2)) return 0;
    if (!GE(c->g, 0)) return 0;
    if (!GT(c->g, 1)) return 0;
    if (!LT(c->g, n)) return 0;
    if (!GE(c->count, 0)) return 0;
    if (!GT(c->count, 0)) return 0;
    u64 lim = SUB(n, 1);
    if (!F(rows)(n, lim, c->g, c->fs, 0, 1, 1, c->count)) return 0;
    return EQ(F(power)(c->g, lim, n), 1);
}
static answer F(run)(void *p) {
    const input *x = p;
    const answer no = {"truth.0", 0, 0};
    if (!EQ(x->len, 2)) return no;
    if (!GE(x->n, 0)) return no;
    if (!x->claim) return F(prime)(x->n, &x->proof) ? (answer){"prime.0", 0, 0} : no;
    if (x->claim == 1) {
        if (!GT(x->n, 1)) return no;
        if (!EQ(x->clen, 2)) return no;
        if (!GE(x->a, 0)) return no;
        if (!GE(x->b, 0)) return no;
        if (!GT(x->a, 1)) return no;
        if (!GT(x->b, 1)) return no;
        if (!LT(x->a, x->n)) return no;
        if (!LT(x->b, x->n)) return no;
        return EQ(F(mul)(x->a, x->b), x->n) ? (answer){"composite.0", 0, 0} : no;
    }
    return EQ(x->clen, 0) ? (answer){"unknown.0", 0, 0} : no;
}
#endif
