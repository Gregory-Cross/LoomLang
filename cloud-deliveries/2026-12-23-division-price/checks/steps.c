/* A machine that takes the steps of a division and of a product, one action at a time, and holds each action to the unit.
   PROPOSED schedules, author evidence. The unit, checked by end() after EVERY action:
     at most one digit of n, at most one digit of d, at most one place of the buffer read or changed,
     at most one place of the store read or changed, at most one cell formed, small state below 16.
   Schedules: 0 draft (restoring, three sweeps a round)       1 the reader's change 1 (own sweep for the correction)
              2 ours (the correction and the remainder in one sweep)
   keep=0: two passes.  keep=1: change 2, the first pass keeps its digits.  strict=1: at most ONE operand digit in all in one action. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define M 700
typedef unsigned char u8;
static u8 n[M],d[M],buf[M],st[M],q[M],r[M];
static int a,b,B,K,strict,fault;
static long acts,done;                       /* reserved, carried out */
static int rn,rd,pb,ps,cells,small;          /* of the action under way */
static long total_cells; static int maxsmall;
static void die(const char *s){ fprintf(stderr,"UNIT BROKEN: %s a=%d b=%d\n",s,a,b); exit(3); }
static void begin(void){ rn=rd=cells=0; pb=ps=-1; small=0; }
static void end(void){
    if(rn>1) die("two digits of n"); if(rd>1) die("two digits of d");
    if(strict && rn+rd>1) die("a digit of n and one of d"); if(cells>1) die("two cells");
    if(small>15) die("small state"); if(small>maxsmall) maxsmall=small;
    ++acts; ++done; }
static void skip(long k){ acts+=k; }
static int N(int i){ if(i<0||i>=a) die("n outside"); ++rn; return n[i]; }
static int D(int i){ if(i==b) return 0; if(i<0||i>b) die("d outside"); ++rd; return d[i]; }
static void at(int i){ if(i<0||i>=B) die("buffer outside"); if(pb>=0&&pb!=i) die("two buffer places"); pb=i; }
static int G(int i){ at(i); return buf[i]; }
static void P(int i,int v){ at(i); buf[i]=(u8)v; }
static void S(int i,int v){ if(ps>=0&&ps!=i) die("two store places"); ps=i; st[i]=(u8)v; }
static int  L(int i){ if(ps>=0&&ps!=i) die("two store places"); ps=i; return st[i]; }
static void cell(u8 *to,int i,int v){ to[i]=(u8)v; ++cells; ++total_cells; }

/* one pass of a division. size: note widths. emit: form cells below the noted widths. store: keep the digits of q */
static void pass(int kind,int size,int emit,int store,int *wq,int *wr){
    int held=0;                                          /* strict only: the digit fetched beforehand */
    for(int i=B-1;i>=0;--i){ begin(); P(i, i<=b-2 ? N(i+K) : 0); end(); }                      /* load */
    if(strict && kind){ begin(); held=N(K-1); small=held; end(); }
    int neg=0;
    for(int k=K-1;k>=0;--k){
        int x;
        if(kind==0){
            /* shift, down: place i gets the digit of place i-1. That touches two places, so carry it the other way: go down
               as the page says, reading i-1 before writing i. The page counts this as one action; allow it here only for the draft */
            for(int i=B-1;i>=0;--i){ begin(); buf[i]= i? buf[i-1] : (u8)N(k); end(); }
            int rel=0;
            for(int i=B-1;i>=0;--i){ begin(); int u=G(i),v=D(i); small=rel*4+u*2+v; if(!rel&&u!=v) rel=u>v?1:2; end(); }
            if(rel!=2){ int bo=0; for(int i=0;i<B;++i){ begin(); int u=G(i),v=D(i); small=bo*4+u*2+v; int t=u-v-bo; P(i,t&1); bo=t<0; end(); } if(bo) die("borrow left"); }
            else skip(B);
            x=rel!=2;
        } else {
            /* ONE sweep up: new digit i = (old digit i-1, or the new digit of n at place 0) + (digit i of d, turned if we subtract) + carry.
               What passes from place to place: the old digit of this place, and the carry. */
            int prev=0,carry=!neg;                       /* s>=0: add the complement of d and 1. s<0: add d */
            for(int i=0;i<B;++i){ begin();
                if(!i) prev= strict ? held : N(k);
                int t=prev+(D(i)^!neg)+carry;            /* 0..3 takes the place of prev, the digit of d and the carry */
                int old=G(i); small=(neg*4+t)*2+old;     /* 16 values */
                P(i,t&1); prev=old; carry=t>>1; end(); }
            neg=buf[B-1]; x=!neg;
        }
        begin();                                                                                /* quotient */
        if(size && !*wq && (x||!k)) *wq=k+1;
        if(emit && k<*wq) cell(q,k,x);
        if(store) S(k,x);
        if(strict && kind && k) held=N(k-1);
        small=held*2+x; end();
    }
    if(kind==1){ if(neg){ int c=0; for(int i=0;i<B;++i){ begin(); int u=G(i),v=D(i); small=c*4+u*2+v; int t=u+v+c; P(i,t&1); c=t>>1; end(); } } else skip(B); }
    if(kind<2) for(int i=b-1;i>=0;--i){ begin(); int v=G(i); small=v; if(size&&!*wr&&(v||!i)) *wr=i+1; if(emit&&i<*wr) cell(r,i,v); end(); }
    else { int c=0; for(int i=0;i<b;++i){ begin(); int u=G(i),v= neg?D(i):0; small=(neg*4+c*2+u)*2+v; int t=u+v+c; c=t>>1; P(i,t&1);
             if(size&&((t&1)||!i)) *wr=i+1; if(emit&&i<*wr) cell(r,i,t&1); end(); } }
}
static void pair(void){ for(int i=0;i<3;++i){ begin(); ++cells; ++total_cells; end(); } }
static long formula(int kind,int keep){
    long k=K,bb=B; long one= kind==0? bb+k*(3*bb+1)+b : kind==1? 2*bb+k*(bb+1)+b : bb+k*(bb+1)+b;
    if(strict&&kind) ++one;
    return (keep? one+a+4 : 2*one+3)+fault;
}
static int divide(int kind,int keep){
    int wq=0,wr=0; acts=done=total_cells=0; memset(q,0,M); memset(r,0,M);
    pass(kind,1,0,keep,&wq,&wr);
    if(total_cells) die("a cell before the check");
    if(!keep){ pass(kind,0,1,0,&wq,&wr); pair(); }
    else {                                               /* emission only writes: K places, b places, 3 for the pair: R in all */
        for(int k=K-1;k>=0;--k){ begin(); int v=L(k); if(k<wq) cell(q,k,v); end(); }
        for(int i=b-1;i>=0;--i){ begin(); int v=G(i); if(i<wr) cell(r,i,v); end(); }
        pair(); }
    if(total_cells!=3+wq+wr) die("cells"); if(acts!=formula(kind,keep)) die("COUNT");
    if(kind==2 && done!=acts) die("a skipped action");
    return 1;
}
/* product: columns. An action of a column adds one product of a digit of n and one of d to a field; closing a column gives one digit. */
static u8 z[2*M]; static long macts;
static int product(int keep){
    int R=a+b,w=1; macts=0; static u8 s2[2*M];
    for(int turn=0;turn<(keep?1:2);++turn){ long sum=0;
        for(int k=0;k<R;++k){ int lo=k<b?0:k-b+1, hi=k<a?k:a-1;
            for(int i=lo;i<=hi;++i){ sum+=n[i]&d[k-i]; ++macts; }
            int v=sum&1; sum>>=1; ++macts; if(!turn){ if(v) w=k+1; if(keep) s2[k]=v; } if(turn&&k<w) z[k]=v; }
        if(sum) die("carry left"); }
    if(keep) for(int k=0;k<R;++k){ ++macts; if(k<w) z[k]=s2[k]; }
    if(macts!=(keep? (long)a*b+2*R : 2*((long)a*b+R))+fault) die("PRODUCT COUNT");
    return w;
}
static int bits(unsigned x){ int k=1; while(x>>=1) ++k; return k; }
static unsigned val(u8*x,int k){ unsigned v=0; while(k--) v=v*2+x[k]; return v; }
static void hex(u8*x,int k){ for(int i=k-1;i>=0;--i) putchar('0'+x[i]); }
int main(int c,char**v){                                  /* steps all W | steps drawn < lines of "n d" in binary; env FAULT adds 1 to the formulas */
    fault= getenv("FAULT")?1:0; long pairs=0,runs=0;
    if(c>2&&!strcmp(v[1],"all")){ int W=atoi(v[2]);
        for(unsigned x=0;x<1u<<W;++x) for(unsigned y=0;y<1u<<W;++y){ a=bits(x); b=bits(y); B=b+1; K=a-b+1;
            for(int i=0;i<a;++i) n[i]=x>>i&1; for(int i=0;i<b;++i) d[i]=y>>i&1;
            for(int keep=0;keep<2;++keep){ memset(z,0,sizeof z); int w=product(keep); if(val(z,2*W)!=x*y||w!=bits(x*y)) die("product wrong"); }
            if(!y||a<b) continue; ++pairs;
            for(int kind=0;kind<3;++kind) for(int keep=0;keep<2;++keep) for(strict=0;strict<=(kind>0);++strict){
                divide(kind,keep); ++runs; if(val(q,a)!=x/y||val(r,b)!=x%y) die("division wrong"); }
            strict=0; }
        printf("all widths to %d: %ld funded divisions, %ld runs, largest small state %d\n",W,pairs,runs,maxsmall); return 0; }
    static char s[M],t[M];
    while(scanf("%699s %699s",s,t)==2){ a=strlen(s); b=strlen(t); B=b+1; K=a-b+1;
        for(int i=0;i<a;++i) n[i]=s[a-1-i]-'0'; for(int i=0;i<b;++i) d[i]=t[b-1-i]-'0';
        int kind=atoi(v[2]),keep=atoi(v[3]); strict=atoi(v[4]);
        divide(kind,keep); hex(q,a); putchar(' '); hex(r,b); memset(z,0,sizeof z); product(keep); putchar(' '); hex(z,a+b); printf(" %ld %ld\n",acts,macts); }
}
