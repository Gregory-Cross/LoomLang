/* The library of the trial compiler (small.py). A value is one word: an odd word w is the number w>>1, an even one is the address of a block.
   A block has a count of its owners and is given back when the last one lets go. Numbers from 2^63 on are blocks too, worked by GMP.
   BIGS=1: every number is such a block, also 0: the form without any knowledge about size. */
#include <gmp.h>
#include <setjmp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <time.h>
#include <unistd.h>
typedef uint64_t N, V;
#define likely(x) __builtin_expect(!!(x),1)
#define rare(x) __builtin_expect(!!(x),0)
#define IN static inline __attribute__((always_inline))
#define COLD static __attribute__((noinline,cold))
enum { TUPLE,CASE,BIG };
typedef struct { uint64_t refs; uint32_t kind,size; uint32_t choice,alt; V f[]; } blk;    /* size: slots, or limbs */
#define B(v) ((blk *)(v))
#define SMALL(v) (!BIGS && ((v)&1))
#define FOREVER (UINT64_C(1)<<50)
static N W,C,GW,GC,steps,live_blocks,made; static jmp_buf again_; static N cnt[];
static V EMPTY,NONE,ORDER[3];
static N SW,SC;                                       /* what a slow operation costs */
/* --- how a run ends */
COLD _Noreturn void done(void) { printf("paid %lu %lu %lu\n",GW-W,GC-C,steps); fflush(stdout); longjmp(again_,2); }
COLD _Noreturn void bug(const char *s) { printf("BROKEN %s\n",s); exit(9); }
COLD _Noreturn void again(void) { longjmp(again_,1); }
COLD _Noreturn void stop(N w,N c,const char *site,N visit) {
    if (w>W) printf("ending work\nplace %lu %s\nmissing %lu\n",visit,site,w-W); else printf("ending construction\nplace %lu %s\nmissing %lu\n",visit,site,c-C);
    done();
}
COLD _Noreturn void certified(const char *site,N visit) { printf("ending work\nplace %lu %s\nmissing null\n",visit,site); done(); }
/* --- blocks */
static blk *pile[16];
IN blk *block(uint32_t kind,N words) {
    blk *b; if (words<16 && pile[words]) { b=pile[words]; pile[words]=*(blk **)b; } else if (!(b=malloc(sizeof *b+8*words))) bug("memory");
    b->refs=1; b->kind=kind; b->size=words; b->choice=b->alt=0; ++live_blocks; ++made; return b;
}
static __attribute__((noinline)) void die(blk *b) {
    blk *list=NULL; b->refs=(N)list; list=b;          /* a list instead of a recursion: values can be deep */
    while ((b=list)) {
        list=(blk *)b->refs;
        if (b->kind!=BIG) for (N i=0;i<b->size;++i) { V v=b->f[i]; if (!SMALL(v) && !--B(v)->refs) { B(v)->refs=(N)list; list=B(v); } }
        --live_blocks; if (b->size<16) { *(blk **)b=pile[b->size]; pile[b->size]=b; } else free(b);
    }
}
IN void drop(V v) { if (!SMALL(v) && rare(!--B(v)->refs)) die(B(v)); }
IN void hold(V v) { if (!SMALL(v)) ++B(v)->refs; }
/* --- numbers */
IN N bits(N x) { return 64-(N)__builtin_clzll(x|1); }
COLD V big_of(N x) { blk *b=block(BIG,1); b->f[0]=x; return (V)b; }
IN V num(N x) { return !BIGS && likely(x>>63==0) ? x<<1|1 : big_of(x); }
IN int isnat(V v) { return SMALL(v) || B(v)->kind==BIG; }
static N width(V v) { return SMALL(v)?bits(v>>1):B(v)->kind==BIG?64*(B(v)->size-1)+bits(B(v)->f[B(v)->size-1]):1; }      /* h: 1 for a tuple or a case */
IN N H(V v) { return likely(SMALL(v))?bits(v>>1):width(v); }
IN N small(V v) { return SMALL(v)?v>>1:B(v)->f[0]; }                   /* only where the number is known to be below 2^63 */
IN N maxi(N a,N b) { return a>b?a:b; }
IN N mini(N a,N b) { return a<b?a:b; }
IN N four(N s) { return 4*bits(2*(s+2)); }
#define ADD_W(a,b) ((a)+(b)+3*(maxi(a,b)+1)+four((a)+(b)))
#define SUB_W(a,b) (2*(a)+(b)+2*(maxi(a,b)+1)+four((a)+(b)))
#define CMP_W(a,b) ((a)+(b)+4+four((a)+(b))+((a)==(b)?2*(a):0))
#define MUL_W(a,b) (((a)+(b))*5+(a)*(b)-((a)+(b))+2*four((a)+(b)))       /* a+b + R + (R+8p) + (ab+2R), R=a+b: 5R+ab+8p */
#define BITW_W(a,b,R) ((a)+(b)+2*(R)+1+four((a)+(b)))
typedef struct { N w,c; } P;
enum { ADD,SUB,MUL,DIVMOD,SHL,SHR,AND,OR,XOR };
static void view(mpz_t z,V v,N *room) { if (SMALL(v)) { *room=v>>1; mpz_roinit_n(z,(mp_limb_t *)room,*room!=0); } else { N n=B(v)->size; while (n && !B(v)->f[n-1]) --n; mpz_roinit_n(z,(mp_limb_t *)B(v)->f,n); } }
static V wrap(const mpz_t z) {
    size_t n=mpz_size(z); if (!BIGS && n<=1) { N x=n?mpz_getlimbn(z,0):0; if (x>>63==0) return x<<1|1; }
    blk *b=block(BIG,n?n:1); b->f[0]=0; memcpy(b->f,mpz_limbs_read(z),8*n); return (V)b;
}
static inline P divprice(N a,N b,N q,N r) {                             /* divisor above 0 */
    N R=a+4,p=four(a+b); if (a<b) return (P){a+b+R+2*p+R,a+4};
    N Bb=b+1,K=maxi(1,a-b+1); return (P){a+b+R+(Bb+K+2*p)+(Bb+K*(Bb+1)+b+R),3+q+r};
}
/* Any operation on any operands. Gives its price in SW, SC. If the work alone isn't there, nothing is computed: the caller ends the run. */
static __attribute__((noinline)) V slow(int op,V x,V y) {
    N a=H(x),b=H(y); if (!isnat(x) || !isnat(y)) { SW=a+b+1; SC=0; return NONE; }
    N rx,ry; mpz_t X,Y,Z; view(X,x,&rx); view(Y,y,&ry); V r=0; N R;
    if (op==SHL) { if (!mpz_sgn(X)) { SW=a+b+2+four(1); SC=1; mpz_init(Z); goto give; } if (b>=bits(W)+2) { SW=~(N)0; SC=0; return 0; } N u=((N)1<<b)-1; R=a+u; SW=a+b+R+four(R)+b+R; SC=a+mpz_get_ui(Y); }
    else if (op==ADD) SW=ADD_W(a,b); else if (op==SUB) SW=SUB_W(a,b); else if (op==MUL) SW=5*(a+b)+a*b+2*four(a+b);
    else if (op==DIVMOD) { if (!mpz_sgn(Y)) { SW=a+b+3+1; SC=3; } else SW=divprice(a,b,0,0).w; }
    else if (op==SHR) { if (b>bits(a)) { SW=a+b+2+4*bits(2*(a+2)); SC=1; mpz_init(Z); goto give; } N l=b==1?0:(N)1<<(b-1); R=a>l+1?a-l:1; SW=a+b+R+4*bits(2*(a+2))+b+R; }
    else { R=op==AND?mini(a,b):maxi(a,b); SW=BITW_W(a,b,R); }
    if (SW>W) { SC=0; return 0; }
    mpz_init(Z);
    switch (op) {
    case ADD: mpz_add(Z,X,Y); break;
    case SUB: if (mpz_cmp(X,Y)>0) mpz_sub(Z,X,Y); break;
    case MUL: mpz_mul(Z,X,Y); break;
    case SHL: if (SC>C) { mpz_clear(Z); return 0; } mpz_mul_2exp(Z,X,mpz_get_ui(Y)); break;
    case SHR: mpz_fdiv_q_2exp(Z,X,mpz_get_ui(Y)); break;
    case AND: mpz_and(Z,X,Y); break; case OR: mpz_ior(Z,X,Y); break; case XOR: mpz_xor(Z,X,Y); break;
    case DIVMOD: { mpz_t Q; mpz_init(Q); if (mpz_sgn(Y)) mpz_fdiv_qr(Q,Z,X,Y); else mpz_set(Z,X);
        blk *t=block(TUPLE,2); t->f[0]=wrap(Q); t->f[1]=wrap(Z); if (mpz_sgn(Y)) SC=divprice(a,b,H(t->f[0]),H(t->f[1])).c; mpz_clear(Q); mpz_clear(Z); return (V)t; }
    }
give: r=wrap(Z); mpz_clear(Z); if (op!=SHL && !(op==SHR && b>bits(a))) SC=H(r); return r;
}
static __attribute__((noinline)) int slow_order(V x,V y) {
    N a=H(x),b=H(y); if (!isnat(x) || !isnat(y)) { SW=a+b+1; SC=0; return 3; }
    N rx,ry; mpz_t X,Y; view(X,x,&rx); view(Y,y,&ry); int k=mpz_cmp(X,Y); SW=CMP_W(a,b); SC=2; return k<0?0:k?2:1;
}
/* --- reading the input: one block per line, parts before wholes */
static V *node; static N nodes;
static void forever(V v) { if (!SMALL(v)) B(v)->refs+=FOREVER; }
static V number(const char *s) { mpz_t z; mpz_init_set_str(z,s,10); V v=wrap(z); mpz_clear(z); forever(v); return v; }
static V tup(N n,const V *f) { blk *b=block(TUPLE,n); for (N i=0;i<n;++i) { b->f[i]=f[i]; hold(f[i]); } forever((V)b); return (V)b; }
static V cas(uint32_t ch,uint32_t alt,V v) { blk *b=block(CASE,1); b->choice=ch; b->alt=alt; b->f[0]=v; hold(v); forever((V)b); return (V)b; }
static V read_input(const char *path) {
    FILE *f=fopen(path,"r"); if (!f || fscanf(f,"%lu",&nodes)!=1) bug("input"); node=malloc(8*nodes); char k; char *s=malloc(1<<20);
    for (N i=0;i<nodes;++i) {
        if (fscanf(f," %c",&k)!=1) bug("input");
        if (k=='N') { if (fscanf(f,"%1048575s",s)!=1) bug("input"); node[i]=number(s); }
        else if (k=='T') { N n; if (fscanf(f,"%lu",&n)!=1) bug("input"); V *v=malloc(8*n+8); for (N j=0;j<n;++j) { N x; if (fscanf(f,"%lu",&x)!=1) bug("input"); v[j]=node[x]; } node[i]=tup(n,v); free(v); }
        else { unsigned c,a; N x; if (fscanf(f,"%u%u%lu",&c,&a,&x)!=3) bug("input"); node[i]=cas(c,a,node[x]); }
    }
    fclose(f); free(s); return node[nodes-1];
}
static const char *const CHOICE[];
static void show(V v) {
    if (isnat(v)) { mpz_t z; N r; view(z,v,&r); mpz_out_str(stdout,10,z); }
    else if (B(v)->kind==TUPLE) { printf("⟨"); for (N i=0;i<B(v)->size;++i) { if (i) printf(","); show(B(v)->f[i]); } printf("⟩"); }
    else { printf("%s.%u(",CHOICE[B(v)->choice],B(v)->alt); show(B(v)->f[0]); printf(")"); }
}
static void answer(V v) { printf("ending result\nanswer "); if (isnat(v)) show(v); else { printf("\""); show(v); printf("\""); } printf("\n"); drop(v); done(); }
