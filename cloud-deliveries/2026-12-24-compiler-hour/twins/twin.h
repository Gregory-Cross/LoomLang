/* Shared by the C twins: reading the input, the clock, the operations and the record.
   Each pNN.c includes itself twice as the body of the program: with REC 0 nothing is written and
   no test for it is left in the code; with REC 1 each operation writes one line. F(name) is
   name_0 or name_1. Numbers that must fit into 64 bits are checked: too long ends the run. */
#ifndef TWIN_H
#define TWIN_H
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef uint64_t u64;
#define CAT2(a, b) a##b
#define CAT1(a, b) CAT2(a, b)
#define F(name) CAT1(name##_, REC)

_Noreturn __attribute__((cold, noinline)) static void die(const char *why) { fprintf(stderr, "%s\n", why); exit(3); }

/* values as read */
typedef struct val { char kind; char *dec; u64 n; struct val **f; } val;    /* N: dec; T: n fields; C: case n, f[0] */
static val *read_val(FILE *f) {
    static char *buf; static size_t cap;
    val *v = calloc(1, sizeof *v);
    char k; int c;
    if (fscanf(f, " %c ", &k) != 1) die("bad input");
    size_t n = 0;
    while ((c = getc(f)) >= '0' && c <= '9') {
        if (n + 2 > cap) buf = realloc(buf, cap = 2 * cap + 64);
        buf[n++] = (char)c;
    }
    if (!n) die("bad input");
    buf[n] = 0;
    v->kind = k;
    if (k == 'N') { v->dec = strdup(buf); return v; }
    v->n = strtoull(buf, 0, 10);
    size_t m = k == 'T' ? v->n : 1;
    v->f = calloc(m + 1, sizeof *v->f);
    for (size_t i = 0; i < m; i++) v->f[i] = read_val(f);
    return v;
}
static inline val *want(val *v, char kind) { if (v->kind != kind) die("input of a kind that this twin does not take"); return v; }
static inline u64 num(val *v) {
    want(v, 'N');
    if (strlen(v->dec) > 18) die("a number of the input is too long for this twin");
    return strtoull(v->dec, 0, 10);
}

/* the record */
static inline void put_u64(u64 v) {
    char b[20]; int i = 20;
    do b[--i] = (char)('0' + v % 10); while (v /= 10);
    fwrite_unlocked(b + i, 1, (size_t)(20 - i), stdout);
}
__attribute__((noinline, unused)) static void log3(const char *op, u64 a, u64 b, u64 r) {
    fputs_unlocked(op, stdout); put_u64(a); putchar_unlocked(' '); put_u64(b); putchar_unlocked(' '); put_u64(r); putchar_unlocked('\n');
}
__attribute__((noinline, unused)) static void logc(u64 a, u64 b) {
    fputs_unlocked("compare ", stdout); put_u64(a); putchar_unlocked(' '); put_u64(b);
    fputs_unlocked(a < b ? " less\n" : a == b ? " equal\n" : " greater\n", stdout);
}
static inline u64 op_add(int rec, u64 a, u64 b) { u64 r; if (__builtin_add_overflow(a, b, &r)) die("a sum is too long for this twin"); if (rec) log3("add ", a, b, r); return r; }
static inline u64 op_mul(int rec, u64 a, u64 b) { u64 r; if (__builtin_mul_overflow(a, b, &r)) die("a product is too long for this twin"); if (rec) log3("mul ", a, b, r); return r; }
static inline u64 op_sub(int rec, u64 a, u64 b) { if (rec) log3("sub ", a, b, a - b); return a - b; }
static inline u64 op_shl(int rec, u64 a, u64 b) { if (b > 62 || a >> (63 - b)) die("a shift is too long for this twin"); if (rec) log3("shl ", a, b, a << b); return a << b; }
static inline u64 op_shr(int rec, u64 a, u64 b) { u64 r = b > 63 ? 0 : a >> b; if (rec) log3("shr ", a, b, r); return r; }
static inline u64 op_and(int rec, u64 a, u64 b) { if (rec) log3("and ", a, b, a & b); return a & b; }
#define ADD(a, b) op_add(REC, a, b)
#define MUL(a, b) op_mul(REC, a, b)
#define SUB(a, b) op_sub(REC, a, b)            /* only where a >= b */
#define SHL(a, b) op_shl(REC, a, b)
#define SHR(a, b) op_shr(REC, a, b)
#define AND(a, b) op_and(REC, a, b)
static inline int op_lt(int rec, u64 a, u64 b) { if (rec) logc(a, b); return a < b; }
static inline int op_le(int rec, u64 a, u64 b) { if (rec) logc(a, b); return a <= b; }
static inline int op_eq(int rec, u64 a, u64 b) { if (rec) logc(a, b); return a == b; }
#define LT(a, b) op_lt(REC, a, b)
#define LE(a, b) op_le(REC, a, b)
#define EQ(a, b) op_eq(REC, a, b)
#define GT(a, b) (!op_le(REC, a, b))
#define GE(a, b) (!op_lt(REC, a, b))
#define COMPARED(a, b) ((void)(REC ? logc(a, b) : (void)0))   /* one comparison with three branches: then use < and == */

#ifdef BIGNUM_H
__attribute__((unused)) static void logn(const char *op, const bn *a, const bn *b, u64 bv, const bn *r, const bn *r2) {
    fputs(op, stdout); bn_write(stdout, a); putchar(' ');
    if (b) bn_write(stdout, b); else put_u64(bv);
    putchar(' '); bn_write(stdout, r);
    if (r2) { putchar(' '); bn_write(stdout, r2); }
    putchar('\n');
}
__attribute__((unused)) static int logbc(const bn *a, const bn *b, u64 bv, int c) {
    fputs("compare ", stdout); bn_write(stdout, a); putchar(' ');
    if (b) bn_write(stdout, b); else put_u64(bv);
    fputs(c < 0 ? " less\n" : c == 0 ? " equal\n" : " greater\n", stdout);
    return c;
}
#endif

/* an answer: a word, with a number in brackets if has is 1; or a number alone if word is 0 */
typedef struct { const char *word; int has; u64 v; } answer;

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (double)t.tv_sec + 1e-9 * (double)t.tv_nsec; }

static int twin_main(int argc, char **argv, void *(*convert)(val *), answer (*plain)(void *), answer (*record)(void *)) {
    if (argc < 3 || argc > 4 || (argc == 4 && strcmp(argv[3], "record"))) die("usage: pNN INPUT.txt REPEAT [record]   (INPUT.txt from prep.py)");
    FILE *f = fopen(argv[1], "r");
    if (!f) die("cannot open the input");
    void *volatile x = convert(read_val(f));           /* volatile: each repetition reads it again */
    fclose(f);
    static char out[1 << 16];
    setvbuf(stdout, out, _IOFBF, sizeof out);
    long repeat = atol(argv[2]);
    volatile answer kept = {0, 0, 0};
    double t = now();
    for (long i = 0; i < repeat; i++) {
        answer r = argc == 4 ? record(x) : plain(x);
        kept.word = r.word; kept.has = r.has; kept.v = r.v;
    }
    t = now() - t;
    if (!kept.word) printf("%llu\n", (unsigned long long)kept.v);
    else if (kept.has) printf("%s(%llu)\n", kept.word, (unsigned long long)kept.v);
    else printf("%s(⟨⟩)\n", kept.word);
    fprintf(stderr, "%.9f\n", t / (double)repeat);
    return 0;
}
#endif
