/* Reviewer's driver. It decides nothing: it prints what the functions under review say, and oracle.py judges.
   P op a b zero grant            a quote
   V op grant flags x y           the whole path; x, y in hexadecimal; flags: p = perturb digits outside the ranges, s = also shared operand
   M ...                          the fixed list of misuse, see misuse() */
#include "a4_nat.h"
#include <stdlib.h>
#include <string.h>

#ifdef BARE
static unsigned char arena[96u<<20];
static size_t arena_at;
static long sys3(long n,long a,long b,long c) { long r; __asm__ volatile("int $0x80":"=a"(r):"a"(n),"b"(a),"c"(b),"d"(c):"memory"); return r; }
void *memset(void *p,int v,size_t n) { unsigned char *q=p; while (n--) *q++=(unsigned char)v; return p; }
void *memcpy(void *p,const void *s,size_t n) { unsigned char *q=p; const unsigned char *t=s; while (n--) *q++=*t++; return p; }
int memcmp(const void *a,const void *b,size_t n) { const unsigned char *p=a,*q=b; for (;n--;++p,++q) if (*p!=*q) return *p<*q?-1:1; return 0; }
size_t strlen(const char *s) { size_t n=0; while (s[n]) ++n; return n; }
void *malloc(size_t n) { n=(n+15)&~(size_t)15; if (n>sizeof arena-arena_at) return 0; void *p=arena+arena_at; arena_at+=n; return p; }
void *calloc(size_t n,size_t s) { void *p=malloc(n*s); if (p) memset(p,0,n*s); return p; }
void free(void *p) { (void)p; }
unsigned long long __udivmoddi4(unsigned long long n,unsigned long long d,unsigned long long *r) {
    unsigned long long q=0,s=0;
    for (int i=64;i--;) { int top=(int)(s>>63); s=s<<1|(n>>i&1); if (top||s>=d) { s-=d; q|=1ull<<i; } }
    if (r) *r=s;
    return q;
}
unsigned long long __udivdi3(unsigned long long n,unsigned long long d) { return __udivmoddi4(n,d,0); }
unsigned long long __umoddi3(unsigned long long n,unsigned long long d) { unsigned long long r; __udivmoddi4(n,d,&r); return r; }
static size_t get(char *p,size_t n) { long r=sys3(3,0,(long)p,(long)n); return r>0?(size_t)r:0; }
static void put(const char *p,size_t n) { while (n) { long r=sys3(4,1,(long)p,(long)n); if (r<=0) return; p+=r; n-=(size_t)r; } }
#define RESET() (arena_at=0)
#else
#include <stdio.h>
static size_t get(char *p,size_t n) { return fread(p,1,n,stdin); }
static void put(const char *p,size_t n) { fwrite(p,1,n,stdout); }
#define RESET() ((void)0)
#endif

static char out[1<<16]; static size_t on;
static void flush(void) { put(out,on); on=0; }
static void ch(char c) { if (on==sizeof out) flush(); out[on++]=c; }
static void str(const char *s) { while (*s) ch(*s++); }
static void num(size_t v) { char b[24]; int i=0; do b[i++]=(char)('0'+v%10); while (v/=10); while (i) ch(b[--i]); }
static void nums(size_t v) { ch(' '); num(v); }
static void hex(const m1_nat *n) { ch(' '); num(n->count); ch(':'); for (size_t i=n->count;i--;) for (int k=28;k>=0;k-=4) ch("0123456789abcdef"[n->limbs[i]>>k&15]); }

static char in[1<<16]; static size_t ia,ib;
static int nextc(void) { if (ia==ib) { ib=get(in,sizeof in); ia=0; if (!ib) return -1; } return (unsigned char)in[ia++]; }
static char tok[1<<20];
static bool token(void) { int c; size_t n=0; while ((c=nextc())==' '||c=='\n'); if (c<0) return false; do { tok[n++]=(char)c; c=nextc(); } while (c>=0&&c!=' '&&c!='\n'&&n<sizeof tok-1); tok[n]=0; return true; }
static size_t dec(void) { token(); size_t v=0; for (char *p=tok;*p;++p) v=v*10+(size_t)(*p-'0'); return v; }
static m1_nat readnat(void) {
    token(); size_t len=strlen(tok),n=(len+7)/8; m1_nat x={n,calloc(n,4)};
    for (size_t i=0;i<len;++i) { char c=tok[len-1-i]; uint32_t v=(uint32_t)(c<='9'?c-'0':c-'a'+10); x.limbs[i/8]|=v<<(4*(i%8)); }
    return x;
}

typedef struct { unsigned pos; size_t first,last; int sweep; } range;
static range reads[8]; static size_t nreads;
void a4_reads(void *ctx,unsigned position,size_t first,size_t last,a4_sweep sweep) { if (ctx!=(void*)reads||nreads==8) { str("BADCTX"); return; } reads[nreads++]=(range){position,first,last,(int)sweep}; }
static const m1_nat *wx,*wy; static unsigned char *tx,*ty;
void a4_watch(const m1_nat *n,size_t i);
void a4_watch(const m1_nat *n,size_t i) {
    if (i>=n->count) { str("OUTOFBOUNDS"); return; }
    if (n==wx&&tx) tx[i]=1;
    if (n==wy&&ty) ty[i]=1;
}
static void show_reads(void) { ch(' '); ch('['); for (size_t i=0;i<nreads;++i) { if (i) ch(';'); num(reads[i].pos); ch(','); num(reads[i].first); ch(','); num(reads[i].last); ch(','); num((size_t)reads[i].sweep); } ch(']'); }
static void show_touch(const unsigned char *t,size_t n) { ch(' '); ch('t'); for (size_t i=0;i<n;) { if (!t[i]) { ++i; continue; } size_t j=i; while (j+1<n&&t[j+1]) ++j; num(i); ch('-'); num(j); ch(','); i=j+1; } }

typedef struct { bool ok; size_t w1,w2; a4_shift s; } sized;
static sized size_pass(a4_op op,const m1_nat *x,const m1_nat *y,const a4_quote *q) {
    sized r={true,0,0,{0,0,false}}; void *c=reads;
    switch (op) {
    case A4_MUL: r.w1=nat_size_mul(x,y,q,c); break;
    case A4_DIVMOD:
        if (q->row==A4_FUNDED) { uint32_t *s=malloc(4*y->count); memset(s,0xa5,4*y->count); nat_size_divmod(x,y,q,s,c,&r.w1,&r.w2); free(s); }
        else { r.w1=1; r.w2=q->a; }
        break;
    case A4_SHL: r.s=nat_size_shl(x,y,q,c); r.w1=r.s.width; break;
    case A4_SHR: r.s=nat_size_shr(y,q,c); r.w1=r.s.width; break;
    case A4_AND: case A4_OR: case A4_XOR: r.w1=nat_size_bits(op,x,y,q,c);
    }
    return r;
}
static bool emit(a4_op op,const m1_nat *x,const m1_nat *y,const a4_quote *q,const sized *z,m1_nat *u,m1_nat *v) {
    void *c=reads; bool ok=false;
    *u=*v=(m1_nat){0};
    size_t n=(z->w1-1)/32+1; *u=(m1_nat){n,calloc(n,4)};
    if (op==A4_DIVMOD) { n=(z->w2-1)/32+1; *v=(m1_nat){n,calloc(n,4)}; }
    switch (op) {
    case A4_MUL: ok=nat_mul(u,x,y,c); break;
    case A4_DIVMOD: {
        uint32_t *s=q->row==A4_FUNDED?malloc(4*y->count):NULL; if (s) memset(s,0x5a,4*y->count);
        ok=nat_divmod(q->row,u,v,x,y,s,c); free(s); break; }
    case A4_SHL: ok=nat_shl(u,x,&z->s,c); break;
    case A4_SHR: ok=nat_shr(u,x,&z->s,c); break;
    case A4_AND: case A4_OR: case A4_XOR: ok=nat_bits(op,u,x,y,z->w1,c);
    }
    return ok;
}
static bool same(const m1_nat *a,const m1_nat *b) { return a->count==b->count&&(!a->count||!memcmp(a->limbs,b->limbs,4*a->count)); }
static bool covered(const range *r,size_t n,unsigned pos,size_t d) { for (size_t i=0;i<n;++i) { size_t l=r[i].first<r[i].last?r[i].first:r[i].last,h=r[i].first<r[i].last?r[i].last:r[i].first; if (r[i].pos==pos&&l<=d&&d<=h) return true; } return false; }
static void copy(m1_nat *d,const m1_nat *s) { *d=(m1_nat){s->count,malloc(4*s->count)}; memcpy(d->limbs,s->limbs,4*s->count); }

/* Flips every digit outside the ranges below the top digit (which is the header's) and counts results that differ, by phase. */
static void perturb(a4_op op,const m1_nat *x,const m1_nat *y,const a4_quote *q,const sized *z,const m1_nat *u,const m1_nat *v,const range *rs,size_t ns,const range *re,size_t ne) {
    size_t tried[2]={0,0},moved[2]={0,0},refused=0;
    for (unsigned pos=1;pos<=2;++pos) {
        size_t w=pos==1?q->a:q->b;
        for (size_t d=0;d+1<w;++d) {
            m1_nat a,b; copy(&a,x); copy(&b,y);
            (pos==1?&a:&b)->limbs[d/32]^=UINT32_C(1)<<(d%32);
            if (!covered(rs,ns,pos,d)) {
                nreads=0; sized t=size_pass(op,&a,&b,q); ++tried[0];
                if (t.w1!=z->w1||t.w2!=z->w2||t.s.amount!=z->s.amount||t.s.zero!=z->s.zero||nreads!=ns) ++moved[0];
            }
            if (!covered(re,ne,pos,d)) {
                m1_nat g,h; nreads=0; bool ok=emit(op,&a,&b,q,z,&g,&h); ++tried[1];
                if (!ok) ++refused; else if (!same(&g,u)||!same(&h,v)||nreads!=ne) ++moved[1];
                m1_nat_clear(&g); m1_nat_clear(&h);
            }
            m1_nat_clear(&a); m1_nat_clear(&b);
        }
    }
    nums(tried[0]); nums(moved[0]); nums(tried[1]); nums(moved[1]); nums(refused);
}
static void quote(a4_quoted k,const a4_quote *q) {
    nums(k); if (k==A4_CAPACITY) return;
    nums(q->row); nums(q->a); nums(q->b); nums(q->m); nums(q->form);
    if (k==A4_CERTIFIED) return;
    nums(q->p); nums(q->R); nums(q->T); nums(q->gamma); nums(q->w); nums(q->c); nums(q->lo); nums(q->hi);
}
static void value(void) {
    a4_op op=(a4_op)dec(); size_t grant=dec(); token(); bool p=tok[0]=='p'||tok[1]=='p',shared=tok[0]=='s'||tok[1]=='s';
    m1_nat x=readnat(),y=readnat(),kx,ky; copy(&kx,&x); copy(&ky,&y);
    size_t a,b; a4_quote q; m1_nat_width(&x,&a); m1_nat_width(&y,&b);
    a4_quoted k=a4_price(op,a,b,m1_nat_zero(&y),grant,&q);
    ch('V'); quote(k,&q);
    if (k==A4_QUOTED&&!(op==A4_DIVMOD&&q.row==A4_ZERO_DIVISOR)) {
        range rs[8],re[8]; size_t ns,ne; m1_nat u,v;
        const m1_nat *yy=&y;
        for (int turn=0;turn<=(shared?1:0);++turn) {
            if (turn) { yy=&x; ch('\n'); ch('S'); }
            wx=&x; wy=yy; tx=calloc(x.count,1); ty=calloc(y.count,1);
            nreads=0; sized z=size_pass(op,&x,yy,&q); ns=nreads; memcpy(rs,reads,sizeof reads);
            nums(z.w1); nums(z.w2); show_reads(); show_touch(tx,x.count); show_touch(ty,y.count);
            memset(tx,0,x.count); memset(ty,0,y.count);
            nreads=0; bool ok=emit(op,&x,yy,&q,&z,&u,&v); ne=nreads; memcpy(re,reads,sizeof reads);
            nums(ok); show_reads(); show_touch(tx,x.count); show_touch(ty,y.count); hex(&u); hex(&v);
            free(tx); free(ty); tx=ty=NULL;
            if (!same(&x,&kx)||!same(&y,&ky)) str(" CHANGED");
            if (p&&!turn) perturb(op,&x,&y,&q,&z,&u,&v,rs,ns,re,ne);
            m1_nat_clear(&u); m1_nat_clear(&v);
        }
    }
    ch('\n');
    m1_nat_clear(&x); m1_nat_clear(&y); m1_nat_clear(&kx); m1_nat_clear(&ky);
}
static m1_nat make(size_t n,uint32_t top) { m1_nat x={n,calloc(n,4)}; x.limbs[n-1]=top; return x; }
static void miss(const char *what,bool ok) { str("M "); str(what); nums(ok); nums(nreads); ch('\n'); nreads=0; }
static void misuse(void) {
    uint32_t s[4]; void *c=reads; nreads=0;
    m1_nat one=make(1,1),two=make(1,2),zero=make(1,0),five=make(1,5),wide=make(3,7),z1=make(1,0),z2=make(2,0),z3=make(3,0),z9=make(9,0),w1=make(1,0);
    a4_shift h;
    miss("mul-long-dest",nat_mul(&z2,&two,&five,c));
    miss("mul-short-dest",nat_mul(&z2,&wide,&five,c));
    miss("mul-zero-long-dest",nat_mul(&z2,&zero,&five,c));
    miss("mul-huge-dest",nat_mul(&z9,&two,&five,c));
    miss("div-no-scratch",nat_divmod(A4_FUNDED,&z1,&w1,&five,&two,NULL,c));
    miss("div-by-zero",nat_divmod(A4_FUNDED,&z1,&w1,&five,&zero,s,c));
    miss("div-zero-row",nat_divmod(A4_ZERO_DIVISOR,&z1,&w1,&five,&zero,s,c));
    miss("div-short-wrong",nat_divmod(A4_SHORT,&z1,&w1,&five,&two,s,c));
    miss("div-funded-wrong",nat_divmod(A4_FUNDED,&z1,&w1,&two,&five,s,c));
    miss("div-long-quotient",nat_divmod(A4_FUNDED,&z2,&w1,&five,&two,s,c));
    miss("div-long-remainder",nat_divmod(A4_FUNDED,&z1,&z2,&five,&two,s,c));
    miss("and-wrong-c",nat_bits(A4_AND,&z1,&five,&two,2,c));
    miss("xor-dest",nat_bits(A4_XOR,&z2,&five,&two,3,c));
    miss("bits-c0",nat_bits(A4_XOR,&z1,&five,&two,0,c));
    h=(a4_shift){40,38,false}; miss("shl-dest",nat_shl(&z1,&two,&h,c));
    h=(a4_shift){66,1,false}; miss("shr-dest",nat_shr(&z1,&wide,&h,c));
    /* a shift whose width does not belong to x: destination size agrees */
    h=(a4_shift){1,0,false}; z1.limbs[0]=0; miss("shl-width-false",nat_shl(&z1,&five,&h,c));
    h=(a4_shift){1,0,false}; z1.limbs[0]=0; miss("shr-width-false",nat_shr(&z1,&five,&h,c));
    h=(a4_shift){1,0,false}; z1.limbs[0]=0; miss("shl-lost-digits",nat_shl(&z1,&wide,&h,c));
    a4_quote q; str("M price-b2-zero"); nums(a4_price(A4_DIVMOD,5,2,true,1,&q)); nums(q.row); ch('\n');
    m1_nat *all[]={&one,&two,&zero,&five,&wide,&z1,&z2,&z3,&z9,&w1}; for (int i=0;i<10;++i) m1_nat_clear(all[i]);
}
static void run(void) {
    while (token()) {
        RESET();
        if (tok[0]=='P') { a4_op op=(a4_op)dec(); size_t a=dec(),b=dec(),z=dec(),g=dec(); a4_quote q; ch('P'); quote(a4_price(op,a,b,z!=0,g,&q),&q); ch('\n'); }
        else if (tok[0]=='V') value();
        else misuse();
    }
    flush();
}
#ifdef BARE
__asm__(".globl _start\n_start: andl $-16,%esp\n call bare_main\n");
void bare_main(void); void bare_main(void) { run(); sys3(1,0,0,0); }
#else
int main(void) { run(); return 0; }
#endif
