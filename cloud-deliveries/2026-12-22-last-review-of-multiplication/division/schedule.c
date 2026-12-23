/* Carries out the schedule of DIVISION-PRICE.md, section 1, action by action, on arrays of binary digits.
   Written from the page; no formula of the price is used while counting.
   usage: schedule small BITS | schedule wide SEED      exit 1 on the first difference */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAX 400
#ifndef FAULT
#define FAULT 0
#endif
typedef unsigned char D;
static long reserved, skipped; static int readn[MAX], readc[MAX], reads_[MAX];
static int width(const D *x, int n){ while(n>1 && !x[n-1]) n--; return n; }
static void die(const char *w,int a,int b){ printf("DIFFERENCE %s at a=%d b=%d\n",w,a,b); exit(1); }
/* one pass; gives q, r and the noted widths */
static void pass(const D *n,int a,const D *d,int b,D *q,D *r,int *wq,int *wr){
  int B=b+1,K=a-b+1,i,k; D s[MAX]; *wq=*wr=0; memset(s,7,sizeof s);
  for(i=B-1;i>=0;i--){ reserved++; if(i>=b-1) s[i]=0; else { s[i]=n[i+K]; readn[i+K]++; } }
  for(k=K-1;k>=0;k--){ int rel=0,x;
    for(i=B-1;i>=0;i--){ reserved++; if(i==B-1 && s[i]) die("a digit is lost by the shift",a,b); if(i) s[i]=s[i-1]; else { s[0]=n[k]; readn[k]++; } }
    for(i=B-1;i>=0;i--){ int t=0; reserved++; if(i<b){ t=d[i]; readc[i]++; } if(!rel && s[i]!=t) rel=s[i]>t?1:-1; }
#if FAULT==1
    if(rel>0) {
#else
    if(rel>=0) {
#endif
      int bo=0; for(i=0;i<B;i++){ int t=0,z; reserved++; if(i<b){ t=d[i]; reads_[i]++; } z=s[i]-t-bo; bo=z<0; s[i]=(D)(z&1); } if(bo) die("a borrow is left",a,b); x=1; }
    else { reserved+=B; skipped+=B; x=0; }
    reserved++; if(!*wq && (x||k==0)) *wq=k+1; q[k]=(D)x;
  }
#if FAULT==2
  for(i=b-2;i>=0;i--)
#else
  for(i=b-1;i>=0;i--)
#endif
  { reserved++; if(!*wr && (s[i]||i==0)) *wr=i+1; r[i]=s[i]; }
}
static long bitsl(long v){ long n=1; while(v>>=1) n++; return n; }
static void one(const D *n,int a,const D *d,int b){
  D q[MAX]={0},r[MAX]={0},p[2*MAX]={0}; int wq,wr,i,j,K=a-b+1,B=b+1,ones=0,P; reserved=skipped=0; memset(readn,0,sizeof readn); memset(readc,0,sizeof readc); memset(reads_,0,sizeof reads_);
  for(P=0;P<2;P++) pass(n,a,d,b,q,r,&wq,&wr);
  reserved+=3;
  if(wq!=width(q,K)||wr!=width(r,b)) die("width",a,b);
  /* n = d q + r and r < d, by schoolbook columns */
  { int col[2*MAX]={0}; for(i=0;i<K;i++) if(q[i]){ ones++; for(j=0;j<b;j++) col[i+j]+=d[j]; } for(i=0;i<b;i++) col[i]+=r[i]; { int c=0; for(i=0;i<a+2;i++){ c+=col[i]; p[i]=(D)(c&1); c>>=1; } } for(i=0;i<a+2;i++) if(p[i]!=(i<a?n[i]:0)) die("n = dq + r",a,b); for(i=b-1;i>=0&&r[i]==d[i];i--); if(i<0||r[i]>d[i]) die("r < d",a,b); }
  { long N=6L*K*B+2L*K+4L*B+1, R=a+4, p1=bitsl(2L*(a+b+2)), w=a+b+R+B+8*p1+N;
    if(reserved!=N) die("count",a,b); if(reserved!=2L*B+2L*K*(3*B+1)+2*b+3) die("count of EDITION.md",a,b); if(skipped!=2L*B*(K-ones)) die("skipped",a,b);
    if(3+wq+wr>R) die("c <= R",a,b); if(w!=2L*(a+b)+5+8*p1+N) die("w",a,b); if(23*w>64*N) die("w/N <= 64/23",a,b); if(19*w>64*(N-skipped)) die("w/A <= 64/19",a,b); }
  for(i=0;i<a;i++) if(readn[i]!=2) die("digits of n",a,b);
  for(i=0;i<b;i++) if(readc[i]!=2*K||reads_[i]!=2*ones) die("digits of d",a,b);
}
static uint64_t S=1; static unsigned rnd(void){ S=S*6364136223846793005ULL+1442695040888963407ULL; return (unsigned)(S>>33); }
static void make(D *x,int w,int kind){ int i; for(i=0;i<w;i++) x[i]=(D)(kind==0?rnd()&1:kind==1?1:0); x[w-1]=1; if(kind==3) x[0]=1; }
int main(int c,char **v){ long cases=0; D n[MAX],d[MAX]; int i;
  if(c==3&&!strcmp(v[1],"small")){ int B=atoi(v[2]); long x,y; for(x=0;x<1L<<B;x++) for(y=1;y<1L<<B;y++){ int a=(int)bitsl(x),b=(int)bitsl(y); if(a<b) continue; for(i=0;i<a;i++) n[i]=(D)(x>>i&1); for(i=0;i<b;i++) d[i]=(D)(y>>i&1); one(n,a,d,b); cases++; } }
  else if(c==3){ static const int E[]={1,2,3,30,31,32,33,34,62,63,64,65,66,95,96,97,126,127,128,129,130,191,192,193,255,256,257}; int nE=(int)(sizeof E/sizeof *E),a,b,k,m; S=strtoull(v[2],0,10);
    for(a=0;a<nE;a++) for(b=0;b<=a;b++) for(k=0;k<4;k++) for(m=0;m<4;m++){ make(n,E[a],k); make(d,E[b],m); one(n,E[a],d,E[b]); cases++;
      if(k==0){ memcpy(n,d,MAX); if(E[a]==E[b]){ one(n,E[a],d,E[b]); /* n = d */ if(E[a]>2){ int z=0; while(z<E[b]-1&&!n[z]) z++; if(z<E[b]-1){ n[z]=0; one(n,E[a],d,E[b]); cases++; /* n < d of the same width: q = 0 */ } } cases++; } } } }
  else return 2;
  printf("%s %s: %ld divisions, no difference\n",v[1],v[2],cases); return 0; }
