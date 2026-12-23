/* One operation on each line of stdin, one answer on each line of stdout. nat_check.py makes the lines and has the right answers.
   Every operand has exactly the storage it needs, so one limb too far is a fault that AddressSanitizer sees.
     P hex            m1_nat_parse of the text with these bytes
     U x v            the functions of one number; v for m1_nat_matches
     B x y            the functions of two numbers, with the storage that the scan asks for, as arith() takes it
     Q a b            the two prices, order_quote, a1_space and bits
     T text v         clamped, a1_at_least, a1_short, remaining, integer
     W width digits   child.c's binary, and then a1_runtime.c's read_natural
     L a b            by_length
     H bits           a1_reserve of a space that the host has not */
#define _GNU_SOURCE
#include "nat_driver.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void die(const char *why) { fprintf(stderr,"driver: %s\n",why); fflush(stdout); exit(9); }
/* What the scan reads: position 1 before position 2 at one index, and the indices upwards. */
typedef struct { size_t count[2],ones[2],last; unsigned pos; bool wrong; } reads;
void a1_bit(void *ctx,unsigned pos,size_t i,unsigned v) {
    reads *s=ctx;
    if (pos<1 || pos>2 || v>1 || i!=s->count[pos-1]) s->wrong=true;
    if (s->count[0]+s->count[1] && (i<s->last || (i==s->last && pos<=s->pos))) s->wrong=true;
    s->last=i; s->pos=pos;
    ++s->count[pos-1]; s->ones[pos-1]+=v;
}
static unsigned value(char c) { return c<='9'?(unsigned)(c-'0'):(unsigned)(c-'a'+10); }
static m1_nat number(const char *hex) {
    size_t n=strlen(hex);
    m1_nat x={(n+7)/8,NULL};
    x.limbs=malloc(x.count*sizeof *x.limbs);
    if (!n || !x.limbs) die("operand");
    for (size_t i=0;i<x.count;++i) x.limbs[i]=0;
    for (size_t i=0;i<n;++i) x.limbs[i/8]|=(uint32_t)value(hex[n-1-i])<<(4*(i%8));
    return x;
}
static void show(const m1_nat *x) {
    printf(" %zu:",x->count);
    for (size_t i=x->count;i--;) printf("%08x",x->limbs[i]);
}
static void quote(bool ok,const a1_quote *q) {
    if (!ok) { printf(" no"); return; }
    printf(" %zu,%zu,%zu,%zu,%zu,%zu,%zu,%zu,%zu,%d",q->a,q->b,q->m,q->p,q->R,q->T,q->w,q->lo,q->hi,q->interval);
}
static void unary(const m1_nat *x,size_t v) {
    size_t w=0; char *s=NULL; m1_nat c={0},p={0};
    if (m1_nat_width(x,&w)!=NAT_OK || m1_nat_decimal(x,&s)!=NAT_OK || m1_nat_copy(&c,x)!=NAT_OK) die("unary");
    printf("%zu %s %d %d %d",w,s,m1_nat_zero(x),m1_nat_matches(x,v),m1_nat_equal(x,&c));
    show(&c);
    m1_num k=m1_nat_predecessor(&p,x);
    printf(" %d",(int)k);
    if (k==NAT_OK) show(&p);
    /* back through the decimal text */
    m1_nat again={0};
    printf(" %d",m1_nat_parse(&again,s)==NAT_OK && m1_nat_equal(&again,x));
    free(s); m1_nat_clear(&c); m1_nat_clear(&p); m1_nat_clear(&again);
}
static void result(bool add,const m1_nat *x,const m1_nat *y,size_t space) {
    m1_nat z={0};
    if (!a1_reserve(&z,space)) die("reserve");
    bool ok=add?nat_add(&z,x,y):nat_sub_floor(&z,x,y);
    if (ok) show(&z); else printf(" false");
    if (ok) { size_t w=0; if (m1_nat_width(&z,&w)!=NAT_OK) die("width"); printf(" %zu",w); }
    m1_nat_clear(&z);
}
static void binary_op(const m1_nat *x,const m1_nat *y) {
    size_t a=0,b=0;
    if (m1_nat_width(x,&a)!=NAT_OK || m1_nat_width(y,&b)!=NAT_OK) die("width");
    printf("%d %d",nat_compare(x,y),m1_nat_equal(x,y));
    for (int add=1;add>=0;--add) {
        a1_quote q; reads s={0}; size_t limbs=0;
        bool ok=a1_price(add,a,b,&q);
        quote(ok,&q);
        if (!ok) die("price");
        size_t w=add?nat_size_add(x,y,&q,&s):nat_size_sub(x,y,&q,&s);
        printf(" %zu %zu,%zu,%zu,%zu,%d",w,s.count[0],s.ones[0],s.count[1],s.ones[1],s.wrong);
        if (!a1_space(w,&limbs)) die("space");
        result(add,x,y,w);
        if (limbs>1) result(add,x,y,32*(limbs-1)); else printf(" -"); /* one limb short: a refusal */
        result(add,x,y,w+32);                                         /* one limb more: the same number */
    }
}
int main(void) {
    char *line=NULL; size_t room=0; ssize_t n;
    while ((n=getline(&line,&room,stdin))>0) {
        if (line[n-1]=='\n') line[--n]='\0';
        char op=line[0],*first=line+2,*second=n>2?strchr(first,' '):NULL;
        if (second) *second++='\0';
        /* exact copies, so a text read past its end is seen */
        char *a=strdup(n>2?first:""),*b=strdup(second?second:"");
        switch (op) {
        case 'P': {
            size_t k=strlen(a)/2; char *t=malloc(k+1); m1_nat x={0};
            for (size_t i=0;i<k;++i) t[i]=(char)(value(a[2*i])*16+value(a[2*i+1]));
            t[k]='\0';
            m1_num s=m1_nat_parse(&x,t);
            printf("%d",(int)s);
            if (s==NAT_OK) show(&x); else if (x.limbs || x.count) die("a refused text left storage");
            m1_nat_clear(&x); free(t); break; }
        case 'U': { m1_nat x=number(a); unary(&x,strtoull(b,NULL,10)); m1_nat_clear(&x); break; }
        case 'B': { m1_nat x=number(a),y=number(b); binary_op(&x,&y); m1_nat_clear(&x); m1_nat_clear(&y); break; }
        case 'Q': {
            size_t u=strtoull(a,NULL,10),v=strtoull(b,NULL,10),c=0; a1_quote q;
            bool ok=a1_price(true,u,v,&q); quote(ok,&q);
            ok=a1_price(false,u,v,&q); quote(ok,&q);
            ok=t_order_quote(u,v,&q); quote(ok,&q);
            ok=a1_space(u,&c); printf(" %d %zu %zu",ok,ok?c:0,t_bits(u));
            break; }
        case 'T': {
            size_t v=strtoull(b,NULL,10),k=0; const char *fault=NULL;
            printf("%zu %d %zu",t_clamped(a),a1_at_least(a,v),a1_short(a,v));
            char *t=t_remaining(a,v,&k,&fault);
            if (fault) printf(" fault"); else printf(" %.*s",(int)k,t);
            free(t); t=t_integer(v,&k); printf(" %.*s",(int)k,t); free(t);
            break; }
        case 'W': {
            bool ok=t_binary(a,b); m1_nat x={0};
            printf("%d",ok);
            if (ok) { if (!t_read_bits(&x,b)) die("bits"); show(&x); }
            m1_nat_clear(&x); break; }
        case 'L': { int d=t_by_length(a,b); printf("%d",(d>0)-(d<0)); break; }
        case 'H': { m1_nat x={0}; bool ok=a1_reserve(&x,strtoull(a,NULL,10)); printf("%d %d",ok,x.limbs!=NULL); m1_nat_clear(&x); break; }
        default: die("operation");
        }
        putchar('\n'); free(a); free(b);
    }
    free(line);
    return ferror(stdout) || fflush(stdout)?9:0;
}
