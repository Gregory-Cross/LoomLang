// Where does the coloured program win? Uses meter.c. usage: crossover all N   (every labelled graph on N vertices)  |  crossover min N K  |  crossover rnd N p samples
#define main meter_main
#include "meter.c"
#undef main
static void reset(void){loc=lit=call=cmp=add_=sub_=get=tup=cas=W=C=Q=L=Lf=S=X=prune=passes=0;depth=0;}
static int one(int a){ arm=a;reset(); loc+=2;lit++;W+=1+1+(1+bits(n))+2;C+=bits(n);cmp++;W+=pcmp(n,cap);C+=2; loc+=2;lit+=3;call+=2;W+=7;dp(2);
 for(int i=n;i>0;i--){loc+=5;lit+=2;call++;W+=8;cmp++;W+=pcmp(i,0);sub_++;W+=psub(i,1);C+=2+bits(i-1);tup++;cas++;W+=bw[i-1]+7;C+=5;}
 loc+=2;lit++;cmp++;W+=3+pcmp(0,0);C+=2; V l[4096];for(int i=0;i<n;i++)l[i]=i; return expand(l,n,0,0,2);}
int main(int c,char**v){ n=atoi(v[2]);cap=n<=17?17:4000;A=calloc(n*n+1,1);for(int i=0;i<4096;i++){bw[i]=bits(i);PA[i]=padd(i,1);}for(int i=0;i<2048;i++)for(int j=0;j<2048;j++)PC[i][j]=pcmp(i,j);
 int m=n*(n-1)/2; if(v[1][0]=='a'){ u64 tot[64]={0},win[64]={0},winP[64]={0},T=0,WW=0,PP=0,sr=0,sc=0; double worst=0,best=9;int bm=0;u64 lone=0;
  for(u64 g=0;g<(1ull<<m);g++){int b=0,e=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){int x=g>>b++&1;e+=x;E(i,j)=E(j,i)=x;}
   int r1=one(0);u64 w=W,p=paid();int r2=one(1);if(r1!=r2){puts("ANSWERS DIFFER");return 1;} sr+=w;sc+=W; tot[e]++;T++; if(W<w){win[e]++;WW++;} if(paid()<p){winP[e]++;PP++;} if(W<w&&!lone){lone=1;printf("first winner: mask=%llu edges=%d raw W=%llu colour W=%llu\n",(unsigned long long)g,e,(unsigned long long)w,(unsigned long long)W);} double q=(double)W/w; if(q>worst)worst=q;if(q<best){best=q;bm=e;} }
  printf("n=%d all %llu labelled graphs: colour W lower on %llu, colour paid lower on %llu; colour W/raw W min %.4f (at %d edges) max %.4f; sum raw W=%llu colour W=%llu\n",n,(unsigned long long)T,(unsigned long long)WW,(unsigned long long)PP,best,bm,worst,(unsigned long long)sr,(unsigned long long)sc);
  if(WW||PP){printf("  by edges (winners W, winners paid / graphs):");for(int e=0;e<=m;e++)if(win[e]||winP[e])printf(" %d:%llu,%llu/%llu",e,(unsigned long long)win[e],(unsigned long long)winP[e],(unsigned long long)tot[e]);puts("");} }
 else if(v[1][0]=='m'){ // min N K: every labelled graph with at most K missing edges
  int K=atoi(v[3]);for(int k=0;k<=K;k++){u64 T=0,a=0,b2=0,g=(1ull<<k)-1;for(;;){int b=0;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)E(i,j)=E(j,i)=!(g>>b++&1);one(0);u64 w=W,p=paid();one(1);T++;a+=W<w;b2+=paid()<p;if(!g)break;u64 c0=g&-g,r=g+c0;g=(((r^g)>>2)/c0)|r;if(g>>m)break;}
   printf("n=%d edges=%d: %llu labelled graphs, colour W lower on %llu, paid lower on %llu\n",n,m-k,(unsigned long long)T,(unsigned long long)a,(unsigned long long)b2);fflush(stdout);} }
 else { double p=atof(v[3]);int k=atoi(v[4]),w1=0,w2=0;double s1=0,s2=0,q1=0,q2=0;s0=n*1000+(u64)(p*100);for(int t=0;t<k;t++){for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)E(i,j)=E(j,i)=rnd()<p; int r=one(0);u64 w=W,pd=paid();q1+=Q;if(r!=one(1)){puts("ANSWERS DIFFER");return 1;}q2+=Q;w1+=W<w;w2+=paid()<pd;s1+=w;s2+=W;}
  printf("n=%3d p=%.2f %d graphs: colour W lower on %5.1f%%, paid lower on %5.1f%%, mean W raw %.0f colour %.0f ratio %.3f, mean visits %.0f / %.0f\n",n,p,k,100.*w1/k,100.*w2/k,s1/k,s2/k,s2/s1,q1/k,q2/k);} return 0;}
