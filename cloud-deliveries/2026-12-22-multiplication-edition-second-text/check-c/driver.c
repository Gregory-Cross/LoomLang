/* One line in, one line out: what a4_nat.c says. The judge is judge.py, which works out the same line from Python integers.
   p OP a b zero grant                 the price of two widths
   v OP grant same x y                 price, sizing, emission of x and y (hexadecimal). same = 1: both operands are one natural
   m OP how x y                        a misuse of the emission after a right sizing; `how` is in misuse() below
   Fields are parted by " ; ". Operands, scratch and results are heap blocks of the exact size, so a sanitizer sees an access outside them. */
#include "a4_nat.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define BUILT 200000 /* a result of more digits is sized and not built */
typedef struct { const m1_nat *x; unsigned char *hit; } slot;
static slot seen[2];
static bool open; /* a pass is under way */
static char told[512];
static size_t length;

#ifdef A4_WATCH
void a4_watch(const m1_nat *,size_t);
void a4_watch(const m1_nat *x,size_t i) {
    if (!open || i>=x->count) { puts("a word was taken outside a pass or outside its number"); fflush(stdout); abort(); }
    for (unsigned k=0;k<2;++k) if (seen[k].x==x) { seen[k].hit[i]=1; return; }
    abort();
}
#endif
void a1_bit(void *ctx,unsigned position,size_t i,unsigned v) { (void)ctx; (void)position; (void)i; (void)v; }
void a4_reads(void *ctx,unsigned position,size_t first,size_t last,a4_sweep sweep) {
    if (ctx!=told) abort(); /* the caller's own pointer comes back */
    length+=(size_t)snprintf(told+length,sizeof told-length," %u:%zu:%zu:%d",position,first,last,(int)sweep);
}
static void start(void) {
    length=0; told[0]=0; open=true;
    for (unsigned k=0;k<2;++k) memset(seen[k].hit,0,seen[k].x->count);
}
/* The ranges that the pass has told, then the words that it has touched, as runs. One natural twice has one slot. */
static void finish(void) {
    open=false;
    printf(" ; R%s ; T",told);
#ifdef A4_WATCH
    for (unsigned k=0;k<(seen[0].x==seen[1].x ? 1u : 2u);++k)
        for (size_t i=0,n=seen[k].x->count;i<n;++i) if (seen[k].hit[i]) {
            size_t low=i;
            while (i+1<n && seen[k].hit[i+1]) ++i;
            printf(" %u:%zu:%zu",k+1,low,i);
        }
#else
    printf(" -");
#endif
}
static m1_nat *read_nat(void) {
    static char *text; static size_t room;
    int c; size_t n=0;
    while ((c=getchar())==' ') {}
    for (;c>='0';c=getchar()) {
        if (n==room) { room=2*room+64; text=realloc(text,room); if (!text) exit(3); }
        text[n++]=(char)c;
    }
    ungetc(c,stdin);
    m1_nat *z=malloc(sizeof *z);
    if (!z || !n) exit(3);
    z->count=(n-1)/8+1;
    z->limbs=calloc(z->count,sizeof *z->limbs);
    if (!z->limbs) exit(3);
    for (size_t i=0;i<n;++i) {
        char d=text[n-1-i];
        z->limbs[i/8]|=(uint32_t)(d<='9' ? d-'0' : d-'a'+10)<<(i%8*4);
    }
    return z;
}
static void show(const m1_nat *z) { /* all words, zeros too */
    putchar(' ');
    for (size_t i=z->count;i--;) printf("%08" PRIx32,z->limbs[i]);
}
static m1_nat reserve(size_t bits,int more) {
    m1_nat z={0};
    size_t n=(bits-1)/32+1;
    if (more<0 && n==1) exit(4);
    if (!a1_reserve(&z,more>0 ? bits+32 : more<0 ? bits-32 : bits)) { puts("no memory"); exit(3); }
    return z;
}
static a4_quoted price(a4_op op,size_t a,size_t b,bool zero,size_t grant,a4_quote *q) {
    a4_quoted s=a4_price(op,a,b,zero,grant,q);
    if (s==A4_CAPACITY) printf("LIMIT");
    else if (s==A4_CERTIFIED) printf("CERTIFIED %zu %zu %zu %d",q->a,q->b,q->m,(int)q->form);
    else printf("%d %zu %zu %zu %zu %zu %zu %zu %zu %zu %d %zu %zu",(int)q->row,q->a,q->b,q->m,q->p,q->R,q->T,q->gamma,q->w,q->c,(int)q->form,q->lo,q->hi);
    return s;
}
/* how: 1/2 the (first) destination has a word more/less, 3/4 the remainder has, 5 no scratch, 6 row SHORT, 7 row ONE, 8 row ZERO_DIVISOR,
   9 row FUNDED, 10/11 the width c is one more/less, 12 SHORT with a scratch (which is no misuse) */
static void operands(char kind) {
    int op; size_t grant=1000000; int same=0,how=0;
    if (scanf("%d",&op)!=1 || (kind=='v' ? scanf("%zu %d",&grant,&same)!=2 : scanf("%d",&how)!=1)) exit(2);
    m1_nat *x=read_nat(),*y=read_nat();
    if (same) { m1_nat_clear(y); free(y); y=x; }
    m1_nat before[2]={{0}};
    size_t a,b;
    if (m1_nat_copy(before,x) || m1_nat_copy(before+1,y) || m1_nat_width(x,&a) || m1_nat_width(y,&b)) exit(3);
    a4_quote q;
    seen[0]=(slot){x,malloc(x->count)}; seen[1]=(slot){y,malloc(y->count)};
    if (!seen[0].hit || !seen[1].hit) exit(3);
    if (price((a4_op)op,a,b,m1_nat_zero(y),grant,&q)==A4_QUOTED && q.row!=A4_ZERO_DIVISOR) {
        size_t c=0,qw=1,rw=a;
        a4_shift shift={0};
        uint32_t *scratch=NULL;
        start();
        if (op==A4_MUL) c=nat_size_mul(x,y,&q,told);
        else if (op==A4_SHL) c=(shift=nat_size_shl(x,y,&q,told)).width;
        else if (op==A4_SHR) c=(shift=nat_size_shr(y,&q,told)).width;
        else if (op!=A4_DIVMOD) c=nat_size_bits((a4_op)op,x,y,&q,told);
        else {
            if (q.row==A4_FUNDED || how==9 || how==12) {
                scratch=malloc(y->count*sizeof *scratch);
                if (!scratch) exit(3);
            }
            if (q.row==A4_FUNDED) nat_size_divmod(x,y,&q,scratch,told,&qw,&rw);
        }
        if (op==A4_DIVMOD) printf(" ; C %zu %zu",qw,rw); else printf(" ; C %zu",c);
        finish();
        if (c<=BUILT) {
            bool ok;
            m1_nat z=reserve(op==A4_DIVMOD ? qw : c,how==1 ? 1 : how==2 ? -1 : 0),r={0};
            a4_row row=how==6 ? A4_SHORT : how==7 ? A4_ONE : how==8 ? A4_ZERO_DIVISOR : how==9 ? A4_FUNDED : q.row;
            if (op==A4_DIVMOD) r=reserve(rw,how==3 ? 1 : how==4 ? -1 : 0);
            start();
            if (op==A4_MUL) ok=nat_mul(&z,x,y,told);
            else if (op==A4_SHL) ok=nat_shl(&z,x,&shift,told);
            else if (op==A4_SHR) ok=nat_shr(&z,x,&shift,told);
            else if (op!=A4_DIVMOD) ok=nat_bits((a4_op)op,&z,x,y,how==10 ? c+1 : how==11 ? c-1 : c,told);
            else ok=nat_divmod(row,&z,&r,x,y,how==5 ? NULL : scratch,told);
            finish();
            printf(" ; E %d",(int)ok);
            if (ok) { show(&z); if (op==A4_DIVMOD) show(&r); }
            m1_nat_clear(&z); m1_nat_clear(&r);
        } else printf(" ; not built");
        free(scratch);
    }
    printf(m1_nat_equal(before,x) && m1_nat_equal(before+1,y) ? " ; kept" : " ; CHANGED");
    free(seen[0].hit); free(seen[1].hit);
    m1_nat_clear(before); m1_nat_clear(before+1);
    if (!same) { m1_nat_clear(y); free(y); }
    m1_nat_clear(x); free(x);
}
int main(void) {
    char kind;
    setvbuf(stdout,NULL,_IOLBF,1<<16);
    while (scanf(" %c",&kind)==1) {
        if (kind=='p') {
            int op,zero; size_t a,b,grant; a4_quote q;
            if (scanf("%d %zu %zu %d %zu",&op,&a,&b,&zero,&grant)!=5) return 2;
            price((a4_op)op,a,b,zero,grant,&q);
        } else operands(kind);
        putchar('\n');
    }
    return 0;
}
