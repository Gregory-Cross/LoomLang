// Hand-written meter for the two programs of card 0264 under E3-b prices (not an interpreter of the document).
// Every branch of every function is counted by hand; totals are formed at the end. Prints one line for each run.
// usage: meter ARM(raw|colour) CAP LIMIT_EVENTS KIND n p seed      KIND: gnp | complete | empty | multi (Turan, parts=p) | cocktail | cycle | paley | file:PATH (n rows of 0/1)
//        | planted (G(n,p) made of two parts: first half p, second half complement) ; LIMIT 0 = none; when reached prints CAPPED
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint64_t u64; typedef uint16_t V;
static int n,cap,arm; static unsigned char *A; static int bw[70000];
#define E(u,v) A[(size_t)(u)*n+(v)]
static int bits(u64 x){int r=0;while(x){r++;x>>=1;}return r?r:1;}
static u64 pcmp(u64 x,u64 y){int a=bits(x),b=bits(y);return a+b+4+4*bits(2*(a+b+2))+(a==b?2*a:0);}
static u64 padd(u64 x,u64 y){int a=bits(x),b=bits(y),m=a>b?a:b;return a+b+3*(m+1)+4*bits(2*(a+b+2));}
static u64 psub(u64 x,u64 y){int a=bits(x),b=bits(y),m=a>b?a:b;return 2*a+b+2*(m+1)+4*bits(2*(a+b+2));}
// kinds
static u64 loc,lit,call,cmp,add_,sub_,get,tup,cas,W,C, Q,L,Lf,S,X,prune, passes, limit; static int depth,capped;
static u64 PC[2048][2048],PA[4096]; // compare(k,best), add(k,1)
static inline void dp(int d){if(d>depth)depth=d;}
static u64 paid(void){return 2+loc+lit+call+cmp+add_+sub_+get+tup+cas;}
static inline void cons(int v){ get++;lit++;loc++; W+=3+1+1; tup++;cas++; W+=bw[v]+4+3; C+=5; } // cons(head(x),...): head read + tuple + case; the tail expression is priced apart
static inline void look(int u,int v){ // edge(g,u,head) compared with 0, reads included
  L++; loc+=6; lit+=2; get+=3; call++; cmp++; W+=6+2+3+(2+bw[u])+(2+bw[v])+1+24; C+=2; }
static inline void tailcall(void){ loc+=3;lit++;get++;call++;W+=3+1+3+1; } // f(g,u,tail(x))
static int colour(const V*p,int m,int d){ // number of greedy classes; prices colour, partition, nonadj
  int c=0; static V buf1[4096],buf2[4096],cls[4096]; V*q=buf1,*r=buf2; memcpy(q,p,m*sizeof(V));
  for(;;){ dp(d); loc++;W++; if(!m){loc++;W++;return c;}
    passes++; loc+=4;lit+=3;call+=2;W+=9; add_++; W+=PA[c]; C+=bits(c+1);
    int a=0,rn=0; dp(d+1);
    for(int i=0;i<m;i++){ int u=q[i]; loc+=9;lit+=4;get+=3;call+=2;cmp++;tup++;cas++; W+=9+4+9+2+24+bw[u]+4+3; C+=2+5; // one element of partition
      int j=a-1,ok=1; dp(d+2);
      for(;j>=0;j--){ loc++;W++; dp(d+3); look(u,cls[j]); if(E(u,cls[j])){lit++;W++;ok=0;break;} tailcall(); }
      if(ok){loc++;lit++;W+=2; cls[a++]=u;} else buf1==q?(buf2[rn++]=u):(buf1[rn++]=u);
    }
    loc+=2;W+=2; // partition on empty: read p, read r
    r=(q==buf1)?buf2:buf1; for(int i=0;i<rn/2;i++){V t=r[i];r[i]=r[rn-1-i];r[rn-1-i]=t;} // built by prepending
    q=r;m=rn;c++; } }
static int expand(const V*p,int m,int k,int best,int d){
  Q++; dp(d); if(limit&&(Q&255)==0&&paid()>limit){capped=1;} if(capped)return best;
  dp(d+1); int b=k>best?k:best; W+=PC[k][best]; cmp++; C+=2; loc+=5; call++; W+=6; // reads k,best, call max, its three reads
  if(arm){ int c=colour(p,m,d+1); loc+=4;lit++;call++;W+=6; add_++;W+=padd(k,c);C+=bits(k+c); cmp++;W+=PC[k+c][b];C+=2; // k; g,p,0,call; b
    if(k+c<=b){loc++;W++;prune++;return b;} loc+=4;call++;W+=5; }
  else { loc+=3;call++;W+=4; }
  V*t=malloc((m+1)*sizeof(V)); best=b; d++; dp(d);
  for(int i=0;i<m&&!capped;i++){ int u=p[i],h=0; X++;
    loc+=11;lit+=4;get+=3;call+=3;W+=11+4+9+3; add_++;W+=PA[k];C+=bits(k+1);
    dp(d+1);
    for(int j=i+1;j<m;j++){ int v=p[j]; loc++;W++; dp(d+2+h); look(u,v); Lf++; tailcall(); if(E(u,v)){cons(v);S++;t[h++]=v;} }
    loc++;lit++;W+=2; dp(d+1+h); // filter on empty
    best=expand(t,h,k+1,best,d+1); }
  loc+=2;W+=2; free(t); return best; }
static u64 s0;static double rnd(void){s0+=0x9E3779B97F4A7C15ull;u64 z=s0;z=(z^(z>>30))*0xBF58476D1CE4E5B9ull;z=(z^(z>>27))*0x94D049BB133111EBull;z^=z>>31;return (z>>11)/9007199254740992.0;}
int main(int c,char**v){ arm=v[1][0]=='c';cap=atoi(v[2]);limit=strtod(v[3],0);char*k=v[4];n=atoi(v[5]);double p=atof(v[6]);s0=atoll(v[7])*1000003ull+n*7919ull+(u64)(p*1e6);
  A=calloc((size_t)n*n+1,1); for(int i=0;i<4096;i++){bw[i]=bits(i);PA[i]=padd(i,1);} for(int i=0;i<2048;i++)for(int j=0;j<2048;j++)PC[i][j]=pcmp(i,j);
  if(!strncmp(k,"file:",5)){FILE*f=fopen(k+5,"r");for(int i=0;i<n*n;i++){int x;if(fscanf(f,"%1d",&x)!=1)return 2;A[i]=x;}fclose(f);}
  else for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){int e=0;
    if(!strcmp(k,"gnp"))e=rnd()<p; else if(!strcmp(k,"complete"))e=1; else if(!strcmp(k,"multi"))e=i%(int)p!=j%(int)p; else if(!strcmp(k,"cocktail"))e=!(i/2==j/2);
    else if(!strcmp(k,"cycle"))e=(j-i==1||j-i==n-1); else if(!strcmp(k,"paley")){int q=0;for(int x=1;x<n;x++)if(x*x%n==j-i)q=1;e=q;} else if(!strcmp(k,"empty"))e=0; else return 2;
    E(i,j)=E(j,i)=e;}
  int ans=0; loc+=2;lit++;W+=1+1+(1+bits(n))+2;C+=bits(n);cmp++;W+=pcmp(n,cap);C+=2; // top, g, length, n, 17
  if(n<=cap){ loc+=2;lit+=3;call+=2;W+=7; dp(2);
    for(int i=n;i>0;i--){loc+=5;lit+=2;call++;W+=8;cmp++;W+=pcmp(i,0);sub_++;W+=psub(i,1);C+=2+bits(i-1);tup++;cas++;W+=bw[i-1]+7;C+=5;}
    loc+=2;lit++;cmp++;W+=3+pcmp(0,0);C+=2;
    V*l=malloc((n+1)*sizeof(V));for(int i=0;i<n;i++)l[i]=i; ans=expand(l,n,0,0,2);} else {lit++;W++;}
  u64 e=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)e+=E(i,j);
  printf("%s %s n=%d edges=%llu ans=%d visits=%llu looks=%llu prune=%llu paid=%llu W=%llu C=%llu depth=%d local=%llu literal=%llu call=%llu compare=%llu add=%llu sub=%llu get=%llu tuple=%llu case=%llu%s\n",
   v[1],k,n,(unsigned long long)e,ans,(unsigned long long)Q,(unsigned long long)L,(unsigned long long)prune,(unsigned long long)paid(),(unsigned long long)W,(unsigned long long)C,depth,
   (unsigned long long)loc,(unsigned long long)lit,(unsigned long long)call,(unsigned long long)cmp,(unsigned long long)add_,(unsigned long long)sub_,(unsigned long long)get,(unsigned long long)tup,(unsigned long long)cas,capped?" CAPPED":"");
  return 0;}
