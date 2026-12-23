/* values.c: largest n with an r-colouring of 1..n without a monochromatic pattern, by going through all colourings with
   the colours used in order of first use. usage: values schur|weak|vdw r l [cap]. Own search, no code of the delivery.
   weak: a+b=c with a<b. vdw: l terms, positive step; prints W-1. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int c[400], best, r, l, kind, cap; static long long nodes; static int bestc[400];
static int bad(int n){ int x=c[n], a, d, i;
  if(kind<2){ for(a=1;2*a<=n;a++){ if(kind==1&&2*a==n) continue; if(c[a]==x&&c[n-a]==x) return 1; } return 0; }
  for(d=1;(l-1)*d<n;d++){ for(i=1;i<l&&c[n-i*d]==x;i++); if(i==l) return 1; } return 0; }
static void go(int n,int used){ int x; if(n-1>best){best=n-1;memcpy(bestc,c,sizeof c);} if(n>cap) return;
  for(x=0;x<r&&x<=used;x++){ c[n]=x; nodes++; if(!bad(n)) go(n+1,used+(x==used)); } }
int main(int k,char**v){ int i; kind=!strcmp(v[1],"schur")?0:!strcmp(v[1],"weak")?1:2; r=atoi(v[2]); l=atoi(v[3]); cap=k>4?atoi(v[4]):399;
  go(1,0); printf("%s r=%d l=%d largest n=%d nodes=%lld%s ",v[1],r,l,best,nodes,best>=cap?" CAPPED":""); for(i=1;i<=best;i++) printf("%d",bestc[i]); puts(""); return 0; }
