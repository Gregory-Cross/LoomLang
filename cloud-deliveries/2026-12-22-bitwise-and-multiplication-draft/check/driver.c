/* One line in, one line out: what the functions of a4_nat.c say about one pair of operands. For compare_with_python.py and replay_cases.py.
   In:  op grant-width same x y       op as in a4_op, x and y in hexadecimal without leading zeros, same=1: both operands are one natural
        p op a b zero grant-width     only the price, for widths of any size
   Out: status row p R T gamma w c form lo hi | size: widths, touched words and announced digits | emission: touched words, results
   Operands, scratch and results are heap blocks of the exact size, so a sanitizer sees any access outside. */
#include "a4_nat.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct { const m1_nat *x; size_t low,high; } span; /* the words of an operand that a phase has touched */
static span seen[2];
static bool live;
void a4_watch(const m1_nat *x,size_t i);
void a4_watch(const m1_nat *x,size_t i) {
    if (!live) { fputs("a digit was read outside a pass\n",stderr); abort(); }
    for (unsigned k=0;k<2;++k) if (seen[k].x==x) {
        if (i<seen[k].low) seen[k].low=i;
        if (i+1>seen[k].high) seen[k].high=i+1;
    }
}
void a1_bit(void *ctx,unsigned position,size_t i,unsigned v) { (void)ctx; (void)position; (void)i; (void)v; }
void a4_reads(void *ctx,unsigned position,size_t first,size_t last,a4_sweep sweep) {
    (void)ctx;
    printf(" r:%u:%zu:%zu:%d",position,first,last,(int)sweep);
}
static void touched(void) {
    for (unsigned k=0;k<2;++k) {
        if (seen[k].high) printf(" t:%u:%zu:%zu",k+1,seen[k].low,seen[k].high-1);
        seen[k].low=SIZE_MAX; seen[k].high=0;
    }
}
static m1_nat *read_nat(const char *hex) {
    size_t n=strlen(hex);
    m1_nat *z=malloc(sizeof *z);
    z->count=(n-1)/8+1;
    z->limbs=calloc(z->count,sizeof *z->limbs);
    for (size_t i=0;i<n;++i) {
        char c=hex[n-1-i];
        z->limbs[i/8]|=(uint32_t)(c<='9' ? c-'0' : c-'a'+10)<<(i%8*4);
    }
    return z;
}
static void show(const m1_nat *z) {
    printf(" %" PRIx32,z->limbs[z->count-1]);
    for (size_t i=z->count-1;i--;) printf("%08" PRIx32,z->limbs[i]);
}
static long wrong; /* so many digits too many, or too few if negative, in every destination: the emission must answer false */
static m1_nat reserve(size_t bits) {
    m1_nat z={0};
    if (wrong>0 || (long)bits>-wrong) bits=(size_t)((long)bits+wrong);
    if (!a1_reserve(&z,bits)) { fputs("no memory\n",stderr); exit(3); }
    return z;
}
static void price(a4_op op,size_t a,size_t b,bool zero,size_t grant,a4_quote *q,a4_quoted *status) {
    *status=a4_price(op,a,b,zero,grant,q);
    if (*status==A4_CAPACITY) { printf("2"); return; }
    if (*status==A4_CERTIFIED) { printf("1 %d",(int)q->form); return; }
    printf("0 %d %zu %zu %zu %zu %zu %zu %d %zu %zu",(int)q->row,q->p,q->R,q->T,q->gamma,q->w,q->c,(int)q->form,q->lo,q->hi);
}
static bool line(size_t limit) {
    static char *text;
    if (!text) text=malloc(limit);
    if (scanf(" %s",text)!=1) return false;
    if (*text=='p') {
        int op,zero; size_t a,b,grant; a4_quote q; a4_quoted status;
        if (scanf("%d %zu %zu %d %zu",&op,&a,&b,&zero,&grant)!=5) exit(2);
        price((a4_op)op,a,b,zero,grant,&q,&status);
        puts("");
        return true;
    }
    a4_op op=(a4_op)atoi(text);
    size_t grant; int same;
    if (scanf("%zu %d",&grant,&same)!=2 || scanf(" %s",text)!=1) exit(2);
    m1_nat *x=read_nat(text);
    if (scanf(" %s",text)!=1) exit(2);
    m1_nat *y=same ? x : read_nat(text);
    m1_nat before[2]={{0}};
    size_t a,b;
    if (m1_nat_copy(before,x) || m1_nat_copy(before+1,y) || m1_nat_width(x,&a) || m1_nat_width(y,&b)) exit(3);
    a4_quote q; a4_quoted status;
    live=false;
    seen[0].x=x; seen[1].x=y;
    seen[0].low=seen[1].low=SIZE_MAX; seen[0].high=seen[1].high=0;
    price(op,a,b,m1_nat_zero(y),grant,&q,&status);
    live=true;
    if (status==A4_QUOTED && !(op==A4_DIVMOD && q.row==A4_ZERO_DIVISOR)) {
        size_t c=0,qw=1,rw=a;
        a4_shift shift={0};
        uint32_t *scratch=NULL;
        printf(" |");
        if (op==A4_MUL) c=nat_size_mul(x,y,&q,NULL);
        else if (op==A4_SHL) c=(shift=nat_size_shl(x,y,&q,NULL)).width;
        else if (op==A4_SHR) c=(shift=nat_size_shr(y,&q,NULL)).width;
        else if (op!=A4_DIVMOD) c=nat_size_bits(op,x,y,&q,NULL);
        else {
            if (q.row==A4_FUNDED) {
                scratch=malloc(y->count*sizeof *scratch);
                nat_size_divmod(x,y,&q,scratch,NULL,&qw,&rw);
            }
            c=3+qw+rw;
        }
        printf(" %zu",c);
        touched();
        printf(" |");
        if (c<=1000000) {
            bool ok;
            m1_nat z=reserve(op==A4_DIVMOD ? qw : c),r={0};
            if (op==A4_MUL) ok=nat_mul(&z,x,y);
            else if (op==A4_SHL) ok=nat_shl(&z,x,&shift);
            else if (op==A4_SHR) ok=nat_shr(&z,x,&shift);
            else if (op!=A4_DIVMOD) ok=nat_bits(op,&z,x,y);
            else {
                r=reserve(rw);
                ok=nat_divmod(&z,&r,x,y,scratch);
            }
            if (!ok) printf(" FALSE");
            show(&z);
            if (r.count) show(&r);
            touched();
            m1_nat_clear(&z); m1_nat_clear(&r);
        } else printf(" -");
        free(scratch);
    }
    if (!m1_nat_equal(before,x) || !m1_nat_equal(before+1,y)) printf(" CHANGED");
    puts("");
    m1_nat_clear(before); m1_nat_clear(before+1);
    if (!same) { m1_nat_clear(y); free(y); }
    m1_nat_clear(x); free(x);
    return true;
}
int main(int argc,char **argv) {
    size_t limit=argc>1 ? strtoull(argv[1],NULL,10) : 1000000;
    if (argc>2) wrong=atol(argv[2]);
    while (line(limit)) {}
    return 0;
}
