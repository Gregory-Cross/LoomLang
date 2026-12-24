/* Natural numbers of any size: 32-bit limbs, lowest first, 64-bit intermediates, schoolbook methods.
   n is the number of limbs in use, without leading zeros; zero has n = 0.
   A result may be one of the operands, except in bn_mul and bn_divmod. */
#ifndef BIGNUM_H
#define BIGNUM_H
#pragma GCC diagnostic ignored "-Wunused-function"
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { uint32_t n, cap, *d; } bn;

static void bn_room(bn *r, size_t cap) {
    if (r->cap >= cap) return;
    if (cap > 0x7fffffff) { fprintf(stderr, "number too long\n"); exit(3); }
    cap += cap / 2 + 2;
    r->d = realloc(r->d, cap * 4);
    if (!r->d) { fprintf(stderr, "out of memory\n"); exit(3); }
    r->cap = (uint32_t)cap;
}
static inline void bn_trim(bn *r, uint32_t n) { while (n && !r->d[n - 1]) n--; r->n = n; }
static inline void bn_swap(bn *a, bn *b) { bn t = *a; *a = *b; *b = t; }
static inline int bn_is0(const bn *a) { return a->n == 0; }

static void bn_set(bn *r, const bn *a) {
    if (r == a) return;
    bn_room(r, a->n);
    if (a->n) memcpy(r->d, a->d, a->n * 4ul);
    r->n = a->n;
}
static void bn_set_u64(bn *r, uint64_t v) {
    bn_room(r, 2);
    r->d[0] = (uint32_t)v; r->d[1] = (uint32_t)(v >> 32);
    bn_trim(r, 2);
}
static int bn_cmp(const bn *a, const bn *b) {
    if (a->n != b->n) return a->n < b->n ? -1 : 1;
    for (uint32_t i = a->n; i--;)
        if (a->d[i] != b->d[i]) return a->d[i] < b->d[i] ? -1 : 1;
    return 0;
}
static void bn_add(bn *r, const bn *a, const bn *b) {
    if (a->n < b->n) { const bn *t = a; a = b; b = t; }
    uint32_t n = a->n, m = b->n, i;
    bn_room(r, n + 1ul);
    uint64_t c = 0;
    for (i = 0; i < m; i++) { c += (uint64_t)a->d[i] + b->d[i]; r->d[i] = (uint32_t)c; c >>= 32; }
    for (; i < n; i++) { c += a->d[i]; r->d[i] = (uint32_t)c; c >>= 32; }
    r->d[n] = (uint32_t)c;
    r->n = n + (c != 0);
}
static void bn_sub(bn *r, const bn *a, const bn *b) {            /* a - b, or 0 if b is larger */
    if (bn_cmp(a, b) < 0) { r->n = 0; return; }
    uint32_t n = a->n, m = b->n, i;
    bn_room(r, n);
    uint64_t c = 0;
    for (i = 0; i < m; i++) { c = (uint64_t)a->d[i] - b->d[i] - c; r->d[i] = (uint32_t)c; c = c >> 63; }
    for (; i < n; i++) { c = (uint64_t)a->d[i] - c; r->d[i] = (uint32_t)c; c = c >> 63; }
    bn_trim(r, n);
}
static void bn_mul(bn *r, const bn *a, const bn *b) {
    uint32_t n = a->n, m = b->n;
    if (!n || !m) { r->n = 0; return; }
    bn_room(r, (size_t)n + m);
    memset(r->d, 0, n * 4ul);
    for (uint32_t j = 0; j < m; j++) {
        uint64_t c = 0, y = b->d[j];
        uint32_t *p = r->d + j;
        for (uint32_t i = 0; i < n; i++) { c += y * a->d[i] + p[i]; p[i] = (uint32_t)c; c >>= 32; }
        p[n] = (uint32_t)c;
    }
    bn_trim(r, n + m);
}
/* Long division (Knuth, volume 2, algorithm D). a mod 0 is a, with quotient 0, as in Loom. */
static void bn_divmod(bn *q, bn *r, const bn *a, const bn *b) {
    if (!b->n || bn_cmp(a, b) < 0) { bn_set(r, a); q->n = 0; return; }
    uint32_t n = b->n, m = a->n - n;
    bn_room(q, m + 1ul);
    if (n == 1) {
        uint64_t c = 0, y = b->d[0];
        for (uint32_t i = a->n; i--;) { c = c << 32 | a->d[i]; q->d[i] = (uint32_t)(c / y); c %= y; }
        bn_trim(q, a->n);
        bn_set_u64(r, c);
        return;
    }
    static uint32_t *v; static uint32_t vcap;                     /* the shifted divisor */
    if (vcap < n) { free(v); vcap = n + n / 2; v = malloc(vcap * 4ul); if (!v) exit(3); }
    int s = __builtin_clz(b->d[n - 1]);
    bn_room(r, a->n + 1ul);
    uint32_t *u = r->d;
    if (s) {
        for (uint32_t i = n - 1; i; i--) v[i] = b->d[i] << s | b->d[i - 1] >> (32 - s);
        v[0] = b->d[0] << s;
        u[a->n] = a->d[a->n - 1] >> (32 - s);
        for (uint32_t i = a->n - 1; i; i--) u[i] = a->d[i] << s | a->d[i - 1] >> (32 - s);
        u[0] = a->d[0] << s;
    } else {
        memcpy(v, b->d, n * 4ul); memcpy(u, a->d, a->n * 4ul); u[a->n] = 0;
    }
    uint64_t top = v[n - 1], next = v[n - 2];
    for (uint32_t j = m + 1; j--;) {
        uint64_t w = (uint64_t)u[j + n] << 32 | u[j + n - 1], h = w / top, l = w % top;
        while (h >> 32 || h * next > (l << 32 | u[j + n - 2])) { h--; l += top; if (l >> 32) break; }
        uint64_t c = 0;                                           /* u -= h * v, c is carry plus borrow */
        for (uint32_t i = 0; i < n; i++) {
            uint64_t p = h * v[i] + c;
            uint32_t t = u[i + j];
            u[i + j] = t - (uint32_t)p;
            c = (p >> 32) + (t < (uint32_t)p);
        }
        uint32_t t = u[j + n];
        u[j + n] = t - (uint32_t)c;
        if (t < c) {                                              /* one too many: add v back */
            h--;
            c = 0;
            for (uint32_t i = 0; i < n; i++) { c += (uint64_t)u[i + j] + v[i]; u[i + j] = (uint32_t)c; c >>= 32; }
            u[j + n] += (uint32_t)c;
        }
        q->d[j] = (uint32_t)h;
    }
    if (s) for (uint32_t i = 0; i < n; i++) u[i] = u[i] >> s | u[i + 1] << (32 - s);
    bn_trim(q, m + 1);
    bn_trim(r, n);
}
static void bn_shl(bn *r, const bn *a, uint64_t k) {
    uint32_t n = a->n;
    if (!n) { r->n = 0; return; }
    if (k >> 36) { fprintf(stderr, "shift too long\n"); exit(3); }
    uint32_t w = (uint32_t)(k / 32), s = k % 32;
    bn_room(r, (size_t)n + w + 1);
    const uint32_t *x = a->d;                                     /* after bn_room: r may be a */
    if (s) {
        r->d[n + w] = x[n - 1] >> (32 - s);
        for (uint32_t i = n - 1; i; i--) r->d[i + w] = x[i] << s | x[i - 1] >> (32 - s);
        r->d[w] = x[0] << s;
    } else {
        r->d[n + w] = 0;
        memmove(r->d + w, x, n * 4ul);
    }
    if (w) memset(r->d, 0, w * 4ul);
    bn_trim(r, n + w + 1);
}
static void bn_shr(bn *r, const bn *a, uint64_t k) {
    if (k / 32 >= a->n) { r->n = 0; return; }
    uint32_t w = (uint32_t)(k / 32), s = k % 32, n = a->n - w;
    bn_room(r, n);
    const uint32_t *x = a->d + w;
    if (s) {
        for (uint32_t i = 0; i + 1 < n; i++) r->d[i] = x[i] >> s | x[i + 1] << (32 - s);
        r->d[n - 1] = x[n - 1] >> s;
    } else memmove(r->d, x, n * 4ul);
    bn_trim(r, n);
}
static void bn_and(bn *r, const bn *a, const bn *b) {
    uint32_t n = a->n < b->n ? a->n : b->n;
    bn_room(r, n);
    for (uint32_t i = 0; i < n; i++) r->d[i] = a->d[i] & b->d[i];
    bn_trim(r, n);
}
static void bn_or(bn *r, const bn *a, const bn *b) {
    if (a->n < b->n) { const bn *t = a; a = b; b = t; }
    uint32_t n = a->n, m = b->n;
    bn_room(r, n);
    for (uint32_t i = 0; i < m; i++) r->d[i] = a->d[i] | b->d[i];
    for (uint32_t i = m; i < n; i++) r->d[i] = a->d[i];
    r->n = n;
}
static void bn_xor(bn *r, const bn *a, const bn *b) {
    if (a->n < b->n) { const bn *t = a; a = b; b = t; }
    uint32_t n = a->n, m = b->n;
    bn_room(r, n);
    for (uint32_t i = 0; i < m; i++) r->d[i] = a->d[i] ^ b->d[i];
    for (uint32_t i = m; i < n; i++) r->d[i] = a->d[i];
    bn_trim(r, n);
}
static void bn_read(bn *r, const char *s) {                       /* decimal digits */
    bn_room(r, strlen(s) / 9 + 2);
    r->n = 0;
    for (; *s >= '0' && *s <= '9'; s++) {
        uint64_t c = (uint64_t)(*s - '0');
        for (uint32_t i = 0; i < r->n; i++) { c += (uint64_t)r->d[i] * 10; r->d[i] = (uint32_t)c; c >>= 32; }
        if (c) r->d[r->n++] = (uint32_t)c;
    }
}
static void bn_write(FILE *f, const bn *a) {                      /* decimal digits, by division by 10^9 */
    static bn t; static uint32_t *part; static size_t cap;
    size_t k = 0;
    if (!a->n) { putc('0', f); return; }
    bn_set(&t, a);
    if (cap < t.n * 2ul + 1) { cap = t.n * 2ul + 1; part = realloc(part, cap * 4); if (!part) exit(3); }
    while (t.n) {
        uint64_t c = 0;
        for (uint32_t i = t.n; i--;) { c = c << 32 | t.d[i]; t.d[i] = (uint32_t)(c / 1000000000); c %= 1000000000; }
        bn_trim(&t, t.n);
        part[k++] = (uint32_t)c;
    }
    fprintf(f, "%u", part[--k]);
    while (k--) {
        char b[9]; uint32_t v = part[k];
        for (int i = 9; i--; v /= 10) b[i] = (char)('0' + v % 10);
        fwrite(b, 1, 9, f);
    }
}
#endif
