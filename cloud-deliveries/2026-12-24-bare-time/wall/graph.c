/* Program 20 of the shelf (no s points all joined, no t points all apart) by hand, for graphs of up to 62 points, with every payment of edition 4.
   The lines follow the sites of program.json. A number is one machine word; there are no blocks, no owners and no tables.
   ONE=1: each step pays by itself, as the edition says it, work first, then construction. A payment that isn't covered ends the run there.
   ONE=0: the steps between two choices pay together, if what is left covers a bound that none of them can exceed. If it doesn't, they would have to be
   paid one by one; this program then only says so, since a run with enough allowance never comes there.
   Input: n s t and the n rows. argv: W C, repeat. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
typedef uint64_t N;
static N W,C,w,c,steps; /* what is left, and what was paid */
static _Noreturn void out(const char *of) { printf("stopped: %s; paid %llu %llu for %llu\n",of,(unsigned long long)w,(unsigned long long)c,(unsigned long long)steps); exit(1); }
#if ONE
static inline void pay(N a,N b) { if (a>W) out("work"); if (b>C) out("construction"); W-=a; C-=b; w+=a; c+=b; ++steps; }
#define ROOM
#else
static inline void pay(N a,N b) { w+=a; c+=b; ++steps; }
/* No step below costs more than 8*64+64 work or 64 construction, and no stretch has more than 40 steps. */
#define ROOM if (W-w<40*576 || C-c<40*64) out("less left than the bound of a stretch");
#endif
static inline N bits(N x) { return 64-(N)__builtin_clzll(x|1); }
static inline void one(void) { pay(1,0); }            /* a literal, a read of a variable, a call */
static inline N p4(N a,N b) { return 4*bits(2*(a+b+2)); }
static inline N max(N a,N b) { return a>b?a:b; }
static inline N min(N a,N b) { return a<b?a:b; }
static inline N add(N x,N y) { N a=bits(x),b=bits(y),m=max(a,b),z=x+y; pay(a+b+m+1+2*(m+1)+p4(a,b),bits(z)); return z; }
static inline N sub(N x,N y) { N a=bits(x),b=bits(y),m=max(a,b),z=x>y?x-y:0; pay(a+b+a+2*(m+1)+p4(a,b),bits(z)); return z; }
static inline int compare(N x,N y) { N a=bits(x),b=bits(y); pay(a+b+3+p4(a,b)+(a==b?1+2*a:1),2); return x<y?0:x==y?1:2; }
static inline N shl(N x,N k) { N a=bits(x),b=bits(k),R=a+((N)1<<b)-1,z=x<<k; pay(a+b+R+4*bits(2*(R+2))+b+R,bits(z)); return z; } /* x > 0 */
static inline N shr(N x,N k) {
    N a=bits(x),b=bits(k),z=k<64?x>>k:0; int gone=b>bits(a);
    N least=gone || b==1?0:(N)1<<(b-1),R=gone?1:a>least+1?a-least:1;
    pay(a+b+R+4*bits(2*(a+2))+(gone?0:b)+R,bits(z)); return z;
}
static inline void word(N a,N b,N R,N z) { pay(a+b+R+p4(a,b)+R+1,bits(z)); }
static inline N and(N x,N y) { N a=bits(x),b=bits(y); word(a,b,min(a,b),x&y); return x&y; }
static inline N or(N x,N y) { N a=bits(x),b=bits(y); word(a,b,max(a,b),x|y); return x|y; }
static inline N xor(N x,N y) { N a=bits(x),b=bits(y); word(a,b,max(a,b),x^y); return x^y; }
static inline void get(N i) { pay(1+bits(i)+1,0); }   /* a tuple has width 1 */
static inline void length(N n) { pay(bits(n)+1,bits(n)); }
/* A call has its arguments paid by the caller, then pays 1. */
static inline N eq(N a,N b) { one(); one(); one(); N r=compare(a,b)==1; one(); return r; }
static inline N lt(N a,N b) { one(); one(); one(); N r=compare(a,b)==0; one(); return r; }
static inline N bit(N a,N i) { one(); one(); one(); a=shr(a,i); one(); return and(a,1); }
static inline int is(N x) { one(); return compare(x,1)==1; } /* compare with the literal 1 */
static N rows[64],n;
static inline N neighbors(N row,N mode) {
    one(); one(); one();
    if (is(eq(mode,0))) { one(); return row; }
    one(); one(); N z=shl(1,n); one(); z=sub(z,1); one(); return xor(z,row);
}
static N sym(N i,N j) {
    for (;;) {
        ROOM one(); one();
        if (!is(lt(j,n))) { one(); return 1; }
        one(); one(); get(i); one(); N x=bit(rows[i],j);
        one(); one(); get(j); one(); N y=bit(rows[j],i);
        if (!is(eq(x,y))) { one(); return 0; }
        one(); one(); one(); one(); one(); j=add(j,1); one();
    }
}
static N valid(N i) {
    for (one();;one()) {
        ROOM one(); one();
        if (!is(lt(i,n))) { one(); return 1; }
        one(); one(); get(i); one(); one(); N z=shl(1,n);
        if (!is(lt(rows[i],z))) { one(); return 0; }
        ROOM one(); one(); get(i); one(); N x=bit(rows[i],i); one();
        if (!is(eq(x,0))) { one(); return 0; }
        one(); one(); one(); one(); one();
        N s=sym(i,0);
        ROOM if (!is(s)) { one(); return 0; }
        one(); one(); one(); one(); i=add(i,1);
    }
}
static N search(N k,N i,N mask,N found,N mode) {
    for (one();;one()) {
        ROOM one(); one();
        if (is(eq(k,0))) { one(); one(); return add(found,1); }
        one(); one();
        if (!is(lt(i,n))) { one(); return 0; }
        one(); one(); N left=sub(n,i); one();
        if (is(lt(left,k))) { one(); return 0; }
        one(); one(); N rest=shr(mask,i); one();
        if (is(eq(rest,0))) { one(); return 0; }
        ROOM one(); one(); N b=bit(mask,i); one();
        if (is(eq(b,1))) {
            one(); one(); one(); one(); N k1=sub(k,1); one(); one(); N i1=add(i,1);
            one(); one(); one(); one(); get(i); one(); N m1=and(mask,neighbors(rows[i],mode));
            one(); one(); one(); N f1=or(found,shl(1,i)); one();
            N s=search(k1,i1,m1,f1,mode);
            ROOM one(); one();
            if (!is(eq(s,0))) { one(); return s; }
        }
        one(); one(); one(); one(); one(); i=add(i,1); one(); one(); one();
    }
}
static const char *run(N s,N t,N *who) {
    one();                                            /* the entry */
    one(); length(4); one();
    if (!is(eq(4,4))) return "bad";
    for (N i=0;i<4;++i) { one(); one(); get(i); }
    one(); length(n); one(); if (!is(eq(n,n))) return "bad";
    one(); one(); if (!is(lt(0,s))) { one(); return "bad"; }
    one(); one(); if (!is(lt(0,t))) { one(); return "bad"; }
    one(); one(); one(); if (!is(valid(0))) { one(); return "bad"; }
    one(); one(); N all=shl(1,n); one(); all=sub(all,1);
    one(); one(); one(); one(); one(); one(); one(); N x=search(s,0,all,0,0);
    one(); one(); if (!is(eq(x,0))) { one(); one(); *who=sub(x,1); pay(bits(*who)+2,2); return "all joined"; }
    one(); one(); one(); one(); one(); one(); one(); x=search(t,0,all,0,1);
    one(); one(); if (!is(eq(x,0))) { one(); one(); *who=sub(x,1); pay(bits(*who)+2,2); return "all apart"; }
    one(); return "none";
}
int main(int k,char **v) {
    unsigned long long a,s,t; if (k!=4 || scanf("%llu%llu%llu",&a,&s,&t)!=3 || a>62) return 2;
    n=a; for (N i=0;i<n;++i) if (scanf("%llu",&a)!=1) return 2; else rows[i]=a;
    const char *say=""; N who=0,g=strtoull(v[1],0,10),h=strtoull(v[2],0,10);
    for (long r=atol(v[3]);r-->0;) { W=g; C=h; w=c=steps=0; say=run(s,t,&who); }
    printf("%s %llu; paid %llu %llu for %llu\n",say,(unsigned long long)who,(unsigned long long)w,(unsigned long long)c,(unsigned long long)steps); return 0;
}
