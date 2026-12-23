/* Reviewer's tests of the author's helper text (included as WIDTH_TEXT) against a1_nat.c and m1_nat.c of the repository. */
#include WIDTH_TEXT
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
void a1_bit(void *c, unsigned p, size_t i, unsigned v) { (void)c; (void)p; (void)i; (void)v; }
static unsigned long long runs, bad;
static void check(int ok, const char *what, size_t a, size_t b) { ++runs; if (!ok && bad++ < 4) printf("  BAD %s at %zu %zu\n", what, a, b); }
static size_t beta(size_t v) { size_t u = 1; while (v /= 2) ++u; return u; }
static m1_nat nat(unsigned __int128 v) { m1_nat n = {4, calloc(4, 4)}; for (int i = 0; i < 4; ++i) n.limbs[i] = (uint32_t)(v >> (32 * i)); while (n.count > 1 && !n.limbs[n.count - 1]) --n.count; return n; }
static size_t beta128(unsigned __int128 v) { size_t u = 1; while (v >>= 1) ++u; return u; }
static void stage(size_t a) {
    a1_width_invoice q = {0}; m1_nat z = {0}; size_t u = beta(a), w = 0; char want[32], *got = NULL;
    check(a1_width_price(a, &q) && q.a == a && q.u == u && q.w == u + 1 && q.c == u, "price", a, u);
    bool ok = a1_width_stage(&z, &q);
    check(ok && z.count == (u - 1) / 32 + 1 && m1_nat_width(&z, &w) == NAT_OK && w == u && m1_nat_matches(&z, a), "stage", a, w);
    if (ok && (a < 1000 || a > SIZE_MAX / 2)) { snprintf(want, sizeof want, "%zu", a); check(m1_nat_decimal(&z, &got) == NAT_OK && !strcmp(got, want), "decimal", a, 0); free(got); }
    m1_nat_clear(&z);
}
static void pair(unsigned __int128 x, unsigned __int128 y) {
    m1_nat X = nat(x), Y = nat(y); size_t a = beta128(x), b = beta128(y), w = 0, m = a > b ? a : b, p = beta(2 * (a + b + 2)), s; a1_quote q;
    check(m1_nat_width(&X, &w) == NAT_OK && w == a, "m1_nat_width", a, w);
    check(nat_compare(&X, &Y) == (x > y) - (x < y), "nat_compare", a, b);
    for (int add = 0; add < 2; ++add) {
        unsigned __int128 r = add ? x + y : x > y ? x - y : 0; size_t c = beta128(r); m1_nat Z = {0};
        check(a1_price(add, a, b, &q) && q.w == a + b + (add ? m + 1 : a) + 4 * p + 2 * (m + 1), "a1_price", a, b);
        s = add ? nat_size_add(&X, &Y, &q, NULL) : nat_size_sub(&X, &Y, &q, NULL);
        check(s == c && c >= q.lo && c <= q.hi, add ? "size add" : "size sub", (size_t)x, (size_t)y);
        check(a1_reserve(&Z, s) && (add ? nat_add(&Z, &X, &Y) : nat_sub_floor(&Z, &X, &Y)) && m1_nat_width(&Z, &w) == NAT_OK && w == c, "fill", a, b);
        m1_nat R = nat(r); check(m1_nat_equal(&Z, &R), "digits", (size_t)x, (size_t)y); m1_nat_clear(&Z); m1_nat_clear(&R);
    }
    m1_nat_clear(&X); m1_nat_clear(&Y);
}
int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    for (size_t a = 1; a <= (size_t)1 << 20; ++a) stage(a);
    for (int k = 0; k < 64; ++k) for (int d = -2; d <= 2; ++d) { size_t a = ((size_t)1 << k) + (size_t)d; if (a && !(k == 0 && d < 0)) stage(a); }
    stage(SIZE_MAX);
    printf("helper: %llu checks, bad %llu\n", runs, bad); unsigned long long h = bad; runs = bad = 0;
    a1_width_invoice q, t; m1_nat z = {0}; uint32_t one = 1;
    check(!a1_width_price(0, &q), "width 0 is refused", 0, 0); check(!a1_width_price(1, NULL), "no place", 0, 0);
    a1_width_price(300, &q);
    t = q; ++t.u; check(!a1_width_stage(&z, &t) && !z.limbs, "changed u", 0, 0); m1_nat_clear(&z);
    t = q; ++t.w; check(!a1_width_stage(&z, &t) && !z.limbs, "changed w", 0, 0);
    t = q; --t.c; check(!a1_width_stage(&z, &t) && !z.limbs, "changed c", 0, 0);
    t = q; t.a = 700; check(!a1_width_stage(&z, &t) && !z.limbs, "changed a, other width", 0, 0);
    m1_nat full = {1, &one}; check(!a1_width_stage(&full, &q) && one == 1, "staging in use", 0, 0);
    m1_nat odd = {3, NULL}; bool took = a1_width_stage(&odd, &q); check(!took, "a count without digits", 0, 0); if (took) m1_nat_clear(&odd);
    check(!a1_width_stage(NULL, &q) && !a1_width_stage(&z, NULL), "no staging, no invoice", 0, 0);
    printf("helper, refusals: %llu checks, bad %llu\n", runs, bad); h += bad; runs = bad = 0;
#ifndef HELPER_ONLY
    for (unsigned x = 0; x < 300; ++x) for (unsigned y = 0; y < 300; ++y) pair(x, y);
    unsigned __int128 e[80]; int n = 0; const int k[] = {31, 32, 33, 63, 64, 65, 95, 96};
    e[n++] = 0; e[n++] = 1; e[n++] = 2;
    for (int i = 0; i < 8; ++i) for (int d = -1; d <= 1; ++d) { e[n++] = ((unsigned __int128)1 << k[i]) + (unsigned __int128)d; }
    for (int i = 0; i < n; ++i) for (int j = 0; j < n; ++j) pair(e[i], e[j]);
    printf("a1_nat and m1_nat: %llu checks, bad %llu\n", runs, bad);
    /* What the functions assume and don't check: a limb list with a zero on top. */
    uint32_t loose[2] = {5, 0}, five[1] = {5}; m1_nat U = {2, loose}, F = {1, five}; size_t w; m1_nat Z = {0}; a1_reserve(&Z, 4);
    m1_nat_width(&U, &w);
    printf("5 with a zero limb on top: width %zu (true 3), nat_compare with 5 gives %d (true 0), nat_add into 4 digits returns %d\n", w, nat_compare(&U, &F), nat_add(&Z, &U, &F));
    m1_nat_clear(&Z);
#endif
    return h || bad;
}
