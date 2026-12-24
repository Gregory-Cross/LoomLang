/* The passes of a4_nat.c alone, fed by nat_fuzz.py. A line: op x y grant-width, x and y in hex. Answers: the quote, the width, the words, the ranges, and
   whether a word was read that has no digit in a range of its pass. Every buffer has its exact size, so a sanitizer sees one word too many. */
#include "a4_nat.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static struct { unsigned p; size_t f, l; int s, pass; } rg[16]; static size_t nr; static int pass;
static unsigned char *seen[2][2]; static const m1_nat *xs[2]; static int alias;
void a4_reads(void *c, unsigned p, size_t f, size_t l, a4_sweep s) { (void)c; rg[nr].p = p; rg[nr].f = f; rg[nr].l = l; rg[nr].s = s; rg[nr++].pass = pass; }
void a1_bit(void *c, unsigned p, size_t i, unsigned v) { (void)c; (void)p; (void)i; (void)v; }
void a4_watch(const m1_nat *x, size_t i) { if (i >= x->count) { puts("OUTSIDE"); exit(9); } for (int k = 0; k < 2; ++k) if (x == xs[k]) seen[pass][k][i] = 1; }
static m1_nat hex(const char *s) {
    size_t n = strlen(s), c = (n + 7) / 8; m1_nat z = {c, calloc(c, 4)};
    for (size_t i = 0; i < n; ++i) { char h = s[n - 1 - i]; uint32_t v = (uint32_t)(h <= '9' ? h - '0' : h - 'a' + 10); z.limbs[i / 8] |= v << (4 * (i % 8)); }
    while (z.count > 1 && !z.limbs[z.count - 1]) --z.count;
    z.limbs = realloc(z.limbs, 4 * z.count); return z;
}
static void show(const m1_nat *z) { putchar(' '); if (z->count > 1 && !z->limbs[z->count - 1]) printf("LOOSE"); for (size_t i = z->count; i--;) printf("%08x", z->limbs[i]); }
static char lx[1 << 20], ly[1 << 20];
int main(void) {
    int op; size_t W;
    while (scanf("%d %1000000s %1000000s %zu", &op, lx, ly, &W) == 4) {
        m1_nat x = hex(lx), y0 = hex(ly); alias = !strcmp(lx, ly); const m1_nat *px = &x, *py = alias ? &x : &y0;
        size_t a, b; m1_nat_width(px, &a); m1_nat_width(py, &b); nr = 0; pass = 0; xs[0] = px; xs[1] = py;
        for (int p = 0; p < 2; ++p) { seen[p][0] = calloc(px->count, 1); seen[p][1] = calloc(py->count, 1); }
        a4_quote q = {0}; a4_quoted k = a4_price((a4_op)op, a, b, op == A4_DIVMOD ? m1_nat_zero(py) : op == A4_SHL && m1_nat_zero(px), W, &q);
        printf("%d %d %zu %zu %zu %zu %zu %zu %d %zu %zu", k, q.row, q.w, q.R, q.T, q.gamma, q.p, q.c, q.form, q.lo, q.hi);
        if (k == A4_QUOTED && q.row != A4_ZERO_DIVISOR && !(op == A4_SHL && q.hi > 3000000)) {
            bool two = op == A4_DIVMOD, need = q.row == A4_FUNDED || op == A4_MUL; size_t w = 0, wq = 1, wr = a; a4_shift s = {0};
            uint32_t *t = need ? calloc(px->count + (op == A4_MUL ? py->count : 1), 4) : NULL;
            if (op == A4_MUL) w = nat_size_mul(px, py, &q, t, 0); else if (q.row == A4_FUNDED) nat_size_divmod(px, py, &q, t, 0, &wq, &wr);
            else if (op == A4_SHL && q.row == A4_ONE) w = (s = nat_size_shl(px, py, &q, 0)).width; else if (op == A4_SHR) w = (s = nat_size_shr(py, &q, 0)).width;
            else if (op >= A4_AND) w = nat_size_bits((a4_op)op, px, py, &q, 0); else w = 1;
            pass = 1; m1_nat z = {0}, r = {0}; bool ok = true;
            if (two) { ok = a1_reserve(&z, wq) && a1_reserve(&r, wr) && nat_divmod(q.row, &z, &r, px, py, t, 0); printf(" | %d %zu %zu", ok, wq, wr); show(&z); show(&r); }
            else { ok = a1_reserve(&z, w); if (op == A4_MUL) ok = ok && nat_mul(&z, px, py, t); else if (op == A4_SHL) ok = ok && (q.row == A4_ZERO_SHIFTED || nat_shl(&z, px, &s, 0));
                else if (op == A4_SHR) ok = ok && nat_shr(&z, px, &s, 0); else ok = ok && nat_bits((a4_op)op, &z, px, py, w, 0); printf(" | %d %zu", ok, w); show(&z); }
            m1_nat_clear(&z); m1_nat_clear(&r); free(t);
        }
        printf(" |"); for (size_t i = 0; i < nr; ++i) printf(" %d:%u:%zu:%zu:%d", rg[i].pass, rg[i].p, rg[i].f, rg[i].l, rg[i].s);
        for (int p = 0; p < 2; ++p) for (int o = 0; o < (alias ? 1 : 2); ++o) for (size_t i = 0; i < xs[o]->count; ++i) if (seen[p][o][i]) {
            int in = 0; for (size_t j = 0; j < nr; ++j) if (rg[j].pass == p && (alias || (int)rg[j].p == o + 1)) { size_t lo = rg[j].f < rg[j].l ? rg[j].f : rg[j].l, hi = rg[j].f ^ rg[j].l ^ lo; in |= lo / 32 <= i && i <= hi / 32; }
            if (!in) printf(" STRAY:%d:%d:%zu", p, o, i); }
        putchar('\n'); for (int p = 0; p < 2; ++p) { free(seen[p][0]); free(seen[p][1]); } m1_nat_clear(&x); m1_nat_clear(&y0);
    }
}
