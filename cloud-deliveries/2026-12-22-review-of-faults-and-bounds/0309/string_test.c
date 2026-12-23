/* The old text of `append`, `put`, `string` against a new one. string_test.py cuts both texts out of a1_records.c and writes old.inc, new.inc and line.inc (the
   structure `line` of a1.h). Every source string is an own malloc of exactly its bytes and its NUL, so AddressSanitizer sees each read past the end. */
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define LOOM_A2
#define LOOM_A3
#define A1_FAIL_KIND 1
static unsigned fail_at; /* A1_FAIL_AT, chosen at run time */
#define A1_FAIL_AT fail_at
#include "line.inc"
typedef struct { size_t n, size[64]; size_t refuse; } store; /* the requests; the refuse-th gives NULL */
static store *now;
static void *asked(void *p, size_t n) {
    if (now->n < 64) now->size[now->n] = n;
    return ++now->n == now->refuse ? NULL : realloc(p, n);
}
#define realloc asked
#define append old_append
#define put old_put
#define string old_string
#include "old.inc"
#undef append
#undef put
#undef string
#define append new_append
#define put new_put
#define string new_string
#include "new.inc"
#undef realloc
static unsigned long long runs, clean, escaped, failed_both, over_both, fewer, shifted, longest;
static void die(const char *why, const unsigned char *s, size_t n) {
    printf("DIFFERENT %s: length %zu, bytes", why, n);
    for (size_t i = 0; i < n && i < 24; ++i) printf(" %02x", s[i]);
    printf("\n"); exit(1);
}
/* An own JSON spelling, so that old and new can't be wrong together. */
static size_t model(char *to, const unsigned char *s, size_t n) {
    size_t k = 0; to[k++] = '"';
    for (size_t i = 0; i < n; ++i) {
        static const char from[] = "\"\\\b\f\n\r\t", into[] = "\"\\bfnrt";
        const char *at = strchr(from, s[i]);
        if (at) { to[k++] = '\\'; to[k++] = into[at - from]; }
        else if (s[i] < 32) k += (size_t)sprintf(to + k, "\\u%04x", s[i]);
        else to[k++] = (char)s[i];
    }
    to[k++] = '"'; return k;
}
/* `before` bytes lie in the line already. limit, planted growth and refused request as asked for. */
static void one(const unsigned char *s, size_t n, size_t before, size_t limit, unsigned plant, size_t refuse) {
    char *own = malloc(n + 1); memcpy(own, s, n); own[n] = 0;
    line l[2]; store st[2]; size_t seen[2] = {0, 0};
    memset(l, 0, sizeof l); memset(st, 0, sizeof st);
    static char fill[4200]; memset(fill, 'x', sizeof fill);
    for (int k = 0; k < 2; ++k) {
        now = st + k; l[k].limit = limit; fail_at = 0;
        for (size_t left = before; left;) { size_t m = left > sizeof fill ? sizeof fill : left; old_append(l + k, fill, m); left -= m; }
        st[k].n = 0; st[k].refuse = refuse; l[k].growth = 0; l[k].witness = seen + k; fail_at = plant;
        if (k) new_string(l + k, own); else old_string(l + k, own);
        /* what follows a string in a record */
        if (k) new_put(l + k, "}"); else old_put(l + k, "}");
    }
    ++runs; if (n > longest) longest = n;
    bool plain = true; for (size_t i = 0; i < n; ++i) if (s[i] < 32 || s[i] == '"' || s[i] == '\\') plain = false;
    if (plain) ++clean; else ++escaped;
    bool requests = st[0].n == st[1].n && !memcmp(st[0].size, st[1].size, sizeof st[0].size);
    if (!requests) { ++fewer; if (n <= 256) die("requests of a string of at most 256 bytes", s, n); if (st[1].n >= st[0].n && !l[0].over && !refuse && !plant) die("more requests", s, n); }
    if (l[0].failed != l[1].failed || l[0].over != l[1].over || seen[0] != seen[1]) {
        if (n > 256 && (plant || refuse)) ++shifted; else die("failure", s, n);
    } else if (l[0].failed) { if (l[0].over) ++over_both; else ++failed_both; }
    else {
        if (l[0].length != l[1].length) die("length", s, n);
        if (l[0].capacity != l[1].capacity) die("capacity", s, n);
        if (memcmp(l[0].data, l[1].data, l[0].length)) die("bytes", s, n);
        char *m = malloc(6 * n + 2); size_t k = model(m, s, n);
        if (l[1].length != before + k + 1 || memcmp(l[1].data + before, m, k) || l[1].data[before + k] != '}') die("own spelling", s, n);
        free(m);
    }
    free(l[0].data); free(l[1].data); free(own);
}
static uint64_t seed = 309; static uint32_t rnd(void) { seed ^= seed << 13; seed ^= seed >> 7; seed ^= seed << 17; return (uint32_t)(seed >> 11); }
static void report(const char *what) {
    printf("%-52s %9llu runs: %llu without escapes, %llu with; both failed %llu, both over the limit %llu; other requests %llu, failure moved %llu; longest %llu\n",
           what, runs, clean, escaped, failed_both, over_both, fewer, shifted, longest);
    runs = clean = escaped = failed_both = over_both = fewer = shifted = longest = 0;
}
int main(void) {
    static unsigned char s[70000];
    one(s, 0, 0, 0, 0, 0);
    for (int a = 1; a < 256; ++a) { s[0] = (unsigned char)a; one(s, 1, 0, 0, 0, 0); for (int b = 1; b < 256; ++b) { s[1] = (unsigned char)b; one(s, 2, 0, 0, 0, 0); } }
    report("empty, all of 1 byte, all of 2 bytes");
    static const unsigned char letter[] = {'a', ' ', '"', '\\', '\n', 1, 31, 127, 128, 255};
    size_t K = sizeof letter;
    for (size_t n = 3, total = K * K * K; n <= 5; ++n, total *= K)
        for (size_t x = 0; x < total; ++x) { size_t y = x; for (size_t i = 0; i < n; ++i, y /= K) s[i] = letter[y % K]; one(s, n, 0, 0, 0, 0); }
    report("all of 3 to 5 bytes over 10 letters");
    for (size_t before = 0; before <= 1100; ++before) for (size_t n = 0; n <= 12; ++n) for (int esc = 0; esc < 2; ++esc) {
        for (size_t i = 0; i < n; ++i) s[i] = (unsigned char)('a' + i); if (esc && n) s[n / 2] = '"'; one(s, n, before, 0, 0, 0); }
    report("each start length 0 to 1100 of the line");
    for (size_t limit = 1; limit <= 40; ++limit) for (size_t before = 0; before <= limit; ++before) for (size_t n = 0; n <= 20; ++n) for (int esc = 0; esc < 2; ++esc) {
        memset(s, 'b', n); if (esc && n) s[n / 2] = 7; one(s, n, before, limit, 0, 0); }
    for (size_t before = 3999000; before <= 4000000; before += 97) for (size_t n = 0; n <= 1200; n += 53) { memset(s, 'b', n); one(s, n, before, 4000000, 0, 0); }
    report("the limit at every distance");
    for (unsigned k = 1; k <= 3; ++k) for (int by = 0; by < 2; ++by) for (size_t before = 0; before <= 1030; before += before < 8 ? 1 : 7) for (size_t n = 0; n <= 256; n += n < 8 ? 1 : 31) for (int esc = 0; esc < 2; ++esc) {
        memset(s, 'c', n); if (esc && n) s[n - 1] = '\\'; one(s, n, before, 0, by ? 0 : k, by ? k : 0); }
    report("k-th request fails, k 1 to 3, strings up to 256");
    for (unsigned k = 1; k <= 3; ++k) for (size_t n = 257; n <= 3000; n += 61) { memset(s, 'd', n); one(s, n, 0, 0, k, 0); one(s, n, 0, 0, 0, k); }
    report("the same, strings of 257 to 3000");
    for (int i = 0; i < 20000; ++i) {
        size_t n = rnd() % (i % 20 ? 700 : 60000); unsigned p = rnd() % 4;
        for (size_t j = 0; j < n; ++j) { uint32_t v = rnd(); s[j] = p == 0 ? (unsigned char)('a' + v % 26) : p == 1 ? (unsigned char)(1 + v % 255) : p == 2 ? (unsigned char)(v % 64 ? 128 + v % 128 : 34) : letter[v % K]; }
        one(s, n, rnd() % 2000, 0, 0, 0);
    }
    report("random, up to 60000 bytes");
    printf("ALL AGREE\n"); return 0;
}
