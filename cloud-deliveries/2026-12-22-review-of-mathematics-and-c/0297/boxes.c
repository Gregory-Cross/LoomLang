/* Own table of fixed polyominoes by (edge perimeter p, cut cells c).
   Method: all n-subsets of every w*h box (w<=h, weight 2 if w<h) as bit masks; keep those touching
   all four sides and connected (mask flood); p by popcounts; c by low-point search.
   usage: gcc -O2 -o boxes boxes.c && ./boxes NMAX [plant 0|1|2|3] [dump]
   plants: 1 = omit the side test; 2 = never count the root as a cut cell; 3 = weight 1 for w<h.
   dump: also print every shape as "n p c cells(10y+x)" (NMAX<=9). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long U;
static int w,h,plant; static U left,right_,top,bot,full;
static U nbr(U m){return ((m&~right_)<<1)|((m&~left)>>1)|((m<<w)&full)|(m>>w);}
static int ord[64],low[64],T,cuts;
static void dfs(int v,int par,U s){
  ord[v]=low[v]=++T; int kids=0,cut=0; U a=nbr(1ULL<<v)&s;
  while(a){int u=__builtin_ctzll(a);a&=a-1; if(u==par)continue;
    if(ord[u]){if(ord[u]<low[v])low[v]=ord[u];}
    else{kids++;dfs(u,v,s);if(low[u]<low[v])low[v]=low[u];if(low[u]>=ord[v])cut=1;}}
  if(par<0)cut=(plant==2)?0:kids>1; cuts+=cut;}
int main(int ac,char**av){
  int N=atoi(av[1]);plant=ac>2?atoi(av[2]):0;int dump=ac>3;
  for(int n=1;n<=N;n++){static U t[80][20];memset(t,0,sizeof t);U tried=0;
    for(w=1;w<=n;w++)for(h=w;w+h-1<=n;h++){ if(w*h<n)continue;
      int L=w*h;full=L==64?~0ULL:(1ULL<<L)-1;left=0;for(int y=0;y<h;y++)left|=1ULL<<(y*w);
      right_=left<<(w-1);bot=(1ULL<<w)-1;top=bot<<(w*(h-1));
      U s=(1ULL<<n)-1; 
      while(s<=full){tried++;
        if(plant==1||((s&left)&&(s&right_)&&(s&top)&&(s&bot))){
          U f=s&-s,g;while((g=(f|nbr(f))&s)!=f)f=g;
          if(f==s){int m=__builtin_popcountll(s&((s&~right_)<<1))+__builtin_popcountll(s&(s<<w));
            int p=4*n-2*m;memset(ord,0,sizeof ord);T=cuts=0;dfs(__builtin_ctzll(s),-1,s);
            t[p][cuts]+=(w<h&&plant!=3)?2:1;
            if(dump)for(int tr=0;tr<(w<h?2:1);tr++){printf("S %d %d %d",n,p,cuts);
              for(U a=s;a;a&=a-1){int v=__builtin_ctzll(a),x=v%w,y=v/w;printf(" %d",tr?10*x+y:10*y+x);}puts("");}
          }}
        U c=s&-s,r=s+c; if(!r)break; s=(((r^s)>>2)/c)|r;}
    }
    U tot=0;for(int p=0;p<80;p++)for(int c=0;c<20;c++)tot+=t[p][c];
    printf("n %d total %llu subsets %llu bins",n,tot,tried);
    for(int p=0;p<80;p++)for(int c=0;c<20;c++)if(t[p][c])printf(" (%d,%d):%llu",p,c,t[p][c]);
    puts("");fflush(stdout);}
  return 0;}
