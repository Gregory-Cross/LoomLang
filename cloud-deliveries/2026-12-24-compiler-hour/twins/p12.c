/* Twin of 12-irreducible-polynomial. A polynomial is a linked list, 0 at its end; LEN is the length of
   the Loom tuple that stands for a link, 2, or for the end, 0. A coefficient {0, m} is m, {1, m} is -m-1.
   New links come from one block, which each repetition starts afresh. Numbers are 64 bits long; a longer
   sum ends the run. */
#ifndef REC
#define _GNU_SOURCE
#include "twin.h"

typedef struct { int neg; u64 m; } zz;
typedef struct poly { zz c; struct poly *next; } poly;
typedef struct nats { u64 c; struct nats *next; } nats;
typedef struct factors { nats *f; struct factors *next; } factors;
typedef struct rows { u64 len, p; factors *fs; struct rows *next; } rows;
typedef struct { u64 len; poly *f; int claim; u64 clen; poly *a, *b; u64 p, s; rows *r; } input;
typedef struct { u64 q, r; } two;

/* links */
typedef struct block { struct block *next; size_t used; char room[1 << 16]; } block;
static block first_block, *cur = &first_block;
static void *next_block(size_t n) {
    if (!cur->next) { cur->next = malloc(sizeof(block)); if (!cur->next) die("out of memory"); cur->next->next = 0; }
    cur = cur->next; cur->used = n;
    return cur->room;
}
static inline void *new_link(size_t n) {
    if (cur->used + n > sizeof cur->room) return next_block(n);
    void *p = cur->room + cur->used;
    cur->used += n;
    return p;
}
static inline poly *plink(zz c, poly *next) { poly *p = new_link(sizeof *p); p->c = c; p->next = next; return p; }
static inline nats *nlink(u64 c, nats *next) { nats *p = new_link(sizeof *p); p->c = c; p->next = next; return p; }
#define LEN(a) ((a) ? 2 : 0)

#define REC 0
#include "p12.c"
#undef REC
#define REC 1
#include "p12.c"

static val *link_of(val *v) { want(v, 'T'); if (v->n != 0 && v->n != 2) die("this twin takes only links of length 0 and 2"); return v->n ? v : 0; }
static poly *get_poly(val *v) {
    if (!link_of(v)) return 0;
    poly *p = malloc(sizeof *p);
    p->c.neg = (int)want(v->f[0], 'C')->n; p->c.m = num(v->f[0]->f[0]); p->next = get_poly(v->f[1]);
    return p;
}
static nats *get_nats(val *v) {
    if (!link_of(v)) return 0;
    nats *p = malloc(sizeof *p);
    p->c = num(v->f[0]); p->next = get_nats(v->f[1]);
    return p;
}
static factors *get_factors(val *v) {
    if (!link_of(v)) return 0;
    factors *p = malloc(sizeof *p);
    p->f = get_nats(v->f[0]); p->next = get_factors(v->f[1]);
    return p;
}
static rows *get_rows(val *v) {
    if (!link_of(v)) return 0;
    rows *p = calloc(1, sizeof *p);
    val *r = want(v->f[0], 'T');
    p->len = r->n;
    if (r->n == 2) { p->p = num(r->f[0]); p->fs = get_factors(r->f[1]); }
    p->next = get_rows(v->f[1]);
    return p;
}
static void *convert(val *v) {
    input *x = calloc(1, sizeof *x);
    x->len = want(v, 'T')->n;
    if (x->len != 2) return x;
    x->f = get_poly(v->f[0]);
    x->claim = (int)want(v->f[1], 'C')->n;
    val *c = want(v->f[1]->f[0], 'T');
    x->clen = c->n;
    if (x->claim == 2) x->r = get_rows(c);
    else if (c->n == 2 && x->claim == 0) { x->a = get_poly(c->f[0]); x->b = get_poly(c->f[1]); }
    else if (c->n == 2) { x->p = num(c->f[0]); x->s = num(c->f[1]); }
    return x;
}
int main(int argc, char **argv) { return twin_main(argc, argv, convert, run_0, run_1); }

#else

static u64 F(size)(zz a) { return a.neg ? ADD(a.m, 1) : a.m; }
static zz F(mixed)(u64 x, u64 y) {
    if (LE(x, y)) return (zz){1, SUB(y, x)};
    return (zz){0, SUB(SUB(x, y), 1)};
}
static zz F(zadd)(zz a, zz b) {
    if (!a.neg) {
        if (!b.neg) return (zz){0, ADD(a.m, b.m)};
        return F(mixed)(a.m, b.m);
    }
    if (!b.neg) return F(mixed)(b.m, a.m);
    return (zz){1, ADD(ADD(a.m, b.m), 1)};
}
static int F(zeq)(zz a, zz b) {
    if (!a.neg) return !b.neg && EQ(a.m, b.m);
    return b.neg && EQ(b.m, a.m);
}
static two F(ladder)(u64 n, u64 step, u64 w) {
    if (LE(step, n)) {
        u64 twice = ADD(step, step);
        two t = F(ladder)(n, twice, ADD(w, w));
        if (LE(step, t.r)) { t.q = ADD(t.q, w); t.r = SUB(t.r, step); }
        return t;
    }
    return (two){0, n};
}
static u64 F(nmul)(u64 a, u64 b) {
    if (EQ(a, 0)) return 0;
    if (EQ(b, 0)) return 0;
    return F(ladder)(b, 1, a).q;
}
static zz F(mulmix)(u64 x, u64 y) {
    if (EQ(x, 0)) return (zz){0, 0};
    return (zz){1, SUB(F(nmul)(x, ADD(y, 1)), 1)};
}
static zz F(zmul)(zz a, zz b) {
    if (!a.neg) {
        if (!b.neg) return (zz){0, F(nmul)(a.m, b.m)};
        return F(mulmix)(a.m, b.m);
    }
    if (!b.neg) return F(mulmix)(b.m, a.m);
    u64 x = ADD(a.m, 1), y = ADD(b.m, 1);
    return (zz){0, F(nmul)(x, y)};
}
static u64 F(rem)(u64 n, u64 d) {
    if (LE(d, n)) {
        u64 r = F(rem)(n, ADD(d, d));
        return LE(d, r) ? SUB(r, d) : r;
    }
    return n;
}
static int F(valid)(const poly *a) {
    if (EQ(LEN(a), 0)) return 1;
    if (!EQ(LEN(a), 2)) return 0;
    if (!EQ(a->c.m, a->c.m)) return 0;
    if (!F(valid)(a->next)) return 0;
    if (EQ(LEN(a->next), 0)) return !EQ(F(size)(a->c), 0);
    return 1;
}
static u64 F(plength)(const poly *a) { return EQ(LEN(a), 0) ? 0 : ADD(1, F(plength)(a->next)); }
static u64 F(nlength)(const nats *a) { return EQ(LEN(a), 0) ? 0 : ADD(1, F(nlength)(a->next)); }
static zz F(ptop)(const poly *a) { while (!EQ(LEN(a->next), 0)) a = a->next; return a->c; }
static u64 F(ntop)(const nats *a) { while (!EQ(LEN(a->next), 0)) a = a->next; return a->c; }
static int F(monic)(const poly *a) {
    if (!F(valid)(a)) return 0;
    if (EQ(LEN(a), 0)) return 0;
    if (EQ(LEN(a->next), 0)) return 0;
    return F(zeq)(F(ptop)(a), (zz){0, 1});
}
static poly *F(cons)(zz a, poly *b) {
    if (EQ(LEN(b), 0) && EQ(F(size)(a), 0)) return 0;
    return plink(a, b);
}
static poly *F(padd)(poly *a, poly *b) {
    if (EQ(LEN(a), 0)) return b;
    if (EQ(LEN(b), 0)) return a;
    zz c = F(zadd)(a->c, b->c);
    return F(cons)(c, F(padd)(a->next, b->next));
}
static poly *F(scale)(const poly *a, zz b) {
    if (EQ(LEN(a), 0)) return 0;
    if (EQ(F(size)(b), 0)) return 0;
    zz c = F(zmul)(a->c, b);
    return plink(c, F(scale)(a->next, b));
}
static poly *F(pmul)(const poly *a, const poly *b) {
    if (EQ(LEN(a), 0)) return 0;
    if (EQ(LEN(b), 0)) return 0;
    poly *s = F(scale)(b, a->c);
    return F(padd)(s, F(cons)((zz){0, 0}, F(pmul)(a->next, b)));
}
static int F(peq)(const poly *a, const poly *b) {
    for (;;) {
        if (EQ(LEN(a), 0)) return EQ(LEN(b), 0);
        if (EQ(LEN(b), 0)) return 0;
        if (!F(zeq)(a->c, b->c)) return 0;
        a = a->next; b = b->next;
    }
}
static poly *F(shift)(const poly *a) {
    if (EQ(LEN(a), 0)) return 0;
    poly *c = F(cons)(a->c, 0);
    poly *x1 = plink((zz){0, 1}, plink((zz){0, 1}, 0));
    return F(padd)(c, F(pmul)(x1, F(shift)(a->next)));
}
static int F(prime)(u64 p) {
    if (EQ(p, 2)) return 1;
    if (EQ(p, 3)) return 1;
    if (EQ(p, 5)) return 1;
    return EQ(p, ADD(3, 4));
}
static u64 F(remint)(zz a, u64 p) {
    u64 r = F(rem)(F(size)(a), p);
    if (!a.neg) return r;
    if (EQ(r, 0)) return 0;
    return SUB(p, r);
}
static int F(eisenlower)(const poly *a, u64 p) {
    for (;;) {
        if (EQ(LEN(a->next), 0)) return 1;
        if (!EQ(F(remint)(a->c, p), 0)) return 0;
        a = a->next;
    }
}
static int F(eisen)(const poly *f, u64 p, u64 s) {
    if (!F(prime)(p)) return 0;
    if (!(EQ(s, 0) || EQ(s, 1))) return 0;
    const poly *g = EQ(s, 0) ? f : F(shift)(f);
    if (!F(eisenlower)(g, p)) return 0;
    return !EQ(F(remint)(g->c, F(nmul)(p, p)), 0);
}
static nats *F(res)(const poly *a, u64 p) {
    if (EQ(LEN(a), 0)) return 0;
    u64 c = F(remint)(a->c, p);
    return nlink(c, F(res)(a->next, p));
}
static int F(nlist_eq)(const nats *a, const nats *b) {
    for (;;) {
        if (EQ(LEN(a), 0)) return EQ(LEN(b), 0);
        if (EQ(LEN(b), 0)) return 0;
        if (!EQ(a->c, b->c)) return 0;
        a = a->next; b = b->next;
    }
}
static int F(resvalid)(const nats *a, u64 p) {
    if (EQ(LEN(a), 0)) return 1;
    if (!EQ(LEN(a), 2)) return 0;
    if (!LT(a->c, p)) return 0;
    return F(resvalid)(a->next, p);
}
static poly *F(natpoly)(const nats *a) { return EQ(LEN(a), 0) ? 0 : plink((zz){0, a->c}, F(natpoly)(a->next)); }
static nats *F(zeros)(u64 k) { return EQ(k, 0) ? 0 : nlink(0, F(zeros)(SUB(k, 1))); }
static int F(nonzero)(const nats *a) {
    for (;;) {
        if (EQ(LEN(a), 0)) return 0;
        if (!EQ(a->c, 0)) return 1;
        a = a->next;
    }
}
static u64 F(addmod)(u64 a, u64 b, u64 p) { u64 s = ADD(a, b); return LT(s, p) ? s : SUB(s, p); }
static u64 F(submod)(u64 a, u64 b, u64 p) { return LT(a, b) ? SUB(ADD(a, p), b) : SUB(a, b); }
static u64 F(mmul)(u64 a, u64 b, u64 p) {
    if (EQ(b, 0)) return 0;
    return F(addmod)(a, F(mmul)(a, SUB(b, 1), p), p);
}
static nats *F(step)(const nats *r, const nats *d, u64 t, u64 c, u64 p) {
    if (EQ(LEN(d), 0)) return 0;
    u64 v = F(submod)(c, F(mmul)(t, d->c, p), p);
    return nlink(v, F(step)(r->next, d->next, t, r->c, p));
}
static nats *F(fieldrem)(const nats *f, const nats *d, u64 p, u64 k) {
    if (EQ(LEN(f), 0)) return F(zeros)(k);
    nats *r = F(fieldrem)(f->next, d, p, k);
    return F(step)(r, d, F(ntop)(r), f->c, p);
}
static int F(digits)(const nats *f, u64 p, u64 k, u64 n, nats *d, u64 i);
static int F(enumerate)(const nats *f, u64 p, u64 k, u64 n, nats *d) {
    if (EQ(n, k)) return F(nonzero)(F(fieldrem)(f, d, p, k));
    return F(digits)(f, p, k, n, d, 0);
}
static int F(digits)(const nats *f, u64 p, u64 k, u64 n, nats *d, u64 i) {
    for (;;) {
        if (EQ(i, p)) return 1;
        u64 m = ADD(n, 1);
        if (!F(enumerate)(f, p, k, m, nlink(i, d))) return 0;
        i = ADD(i, 1);
    }
}
static int F(irdegrees)(const nats *f, u64 p, u64 n, u64 k) {
    for (;;) {
        if (GT(ADD(k, k), n)) return 1;
        if (!F(enumerate)(f, p, k, 0, 0)) return 0;
        k = ADD(k, 1);
    }
}
static int F(irred)(const nats *f, u64 p) {
    if (EQ(LEN(f), 0)) return 0;
    if (EQ(LEN(f->next), 0)) return 0;
    if (!F(resvalid)(f, p)) return 0;
    if (!EQ(F(ntop)(f), 1)) return 0;
    return F(irdegrees)(f, p, SUB(F(nlength)(f), 1), 1);
}
static int F(factorsok)(const factors *a, u64 p) {
    for (;;) {
        if (EQ(LEN(a), 0)) return 1;
        if (!EQ(LEN(a), 2)) return 0;
        if (!F(irred)(a->f, p)) return 0;
        a = a->next;
    }
}
static poly *F(factorprod)(const factors *a) {
    if (EQ(LEN(a), 0)) return plink((zz){0, 1}, 0);
    poly *h = F(natpoly)(a->f);
    return F(pmul)(h, F(factorprod)(a->next));
}
static int F(rowok)(const poly *f, const rows *r) {
    if (!EQ(r->len, 2)) return 0;
    if (!F(prime)(r->p)) return 0;
    if (EQ(LEN(r->fs), 0)) return 0;
    if (!F(factorsok)(r->fs, r->p)) return 0;
    nats *a = F(res)(f, r->p);
    return F(nlist_eq)(a, F(res)(F(factorprod)(r->fs), r->p));
}
static int F(rowsok)(const poly *f, const rows *s) {
    for (;;) {
        if (EQ(LEN(s), 0)) return 1;
        if (!EQ(LEN(s), 2)) return 0;
        if (!F(rowok)(f, s)) return 0;
        s = s->next;
    }
}
static int F(subset)(const factors *a, u64 k) {
    for (;;) {
        if (EQ(k, 0)) return 1;
        if (EQ(LEN(a), 0)) return 0;
        u64 s = SUB(F(nlength)(a->f), 1);
        if (F(subset)(a->next, k)) return 1;
        if (!LE(s, k)) return 0;
        a = a->next; k = SUB(k, s);
    }
}
static int F(allallow)(const rows *s, u64 k) {
    for (;;) {
        if (EQ(LEN(s), 0)) return 1;
        if (!F(subset)(s->fs, k)) return 0;
        s = s->next;
    }
}
static int F(exclude)(const rows *s, u64 n, u64 k) {
    for (;;) {
        if (GT(ADD(k, k), n)) return 1;
        if (F(allallow)(s, k)) return 0;
        k = ADD(k, 1);
    }
}
static int F(modular)(const poly *f, const rows *s) {
    u64 n = F(plength)(f);
    if (!LT(n, ADD(4, 4))) return 0;
    if (EQ(LEN(s), 0)) return 0;
    if (!F(rowsok)(f, s)) return 0;
    return F(exclude)(s, SUB(F(plength)(f), 1), 1);
}
static answer F(run)(void *p) {
    const input *x = p;
    const answer no = {0, 0, 0};
    first_block.used = 0; cur = &first_block;
    if (!EQ(x->len, 2)) return no;
    if (!F(monic)(x->f)) return no;
    if (x->claim == 0) {
        if (!EQ(x->clen, 2)) return no;
        if (!F(monic)(x->a)) return no;
        if (!F(monic)(x->b)) return no;
        return F(peq)(x->f, F(pmul)(x->a, x->b)) ? (answer){"answer.0", 0, 0} : no;
    }
    if (x->claim == 1) {
        if (!EQ(x->clen, 2)) return no;
        return F(eisen)(x->f, x->p, x->s) ? (answer){"answer.1", 0, 0} : no;
    }
    return F(modular)(x->f, x->r) ? (answer){"answer.2", 0, 0} : no;
}
#endif
