/* Count permutations with inv = maj by cycle type. Every permutation is made once from canonical cycles
   (each cycle opened at the smallest unused point), never by listing words.
   build: cc -O2 -o cycles cycles.c    usage: cycles N [plant]
   plant 1: weak instead of strict position weight (maj counts k-1); plant 2: last point left out of inv.
   output: one line per partition: parts (ascending) : class size, matches; then totals. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int n, plant, p[16], len[16], nl; static unsigned used;
static struct { unsigned long long key; long size, hit; } T[256]; static int nt;
static void leaf(void){
  int c[16]={0}, inv=0, maj=0, i; unsigned seen=0; unsigned long long key=0;
  for(i=0;i<n;i++){ if(!(plant==2&&i==n-1)) inv+=__builtin_popcount(seen>>p[i]); seen|=1u<<p[i]; if(i&&p[i-1]>p[i]) maj+= plant==1? i-1:i; }
  for(i=0;i<nl;i++) c[len[i]]++;
  for(i=1;i<=n;i++) key=key*(n+1)+c[i];   /* multiplicities */
  for(i=0;i<nt&&T[i].key!=key;i++); if(i==nt){T[nt++].key=key;}
  T[i].size++; if(inv==maj) T[i].hit++;
}
static void open_(void);
static void grow(int start,int at,int l){
  p[at]=start; len[nl++]=l; open_(); nl--;                       /* close */
  for(int y=start+1;y<n;y++) if(!(used>>y&1)){ used|=1u<<y; p[at]=y; grow(start,y,l+1); used&=~(1u<<y);} }
static void open_(void){ int s=0; while(s<n&&(used>>s&1)) s++; if(s==n){leaf();return;} used|=1u<<s; grow(s,s,1); used&=~(1u<<s); }
int main(int a,char**v){ n=atoi(v[1]); plant=a>2?atoi(v[2]):0; if(n>12) return 2; open_();
  long s=0,h=0,z=0; for(int i=0;i<nt;i++){ unsigned long long k=T[i].key; int c[16]; for(int j=n;j>=1;j--){c[j]=k%(n+1);k/=n+1;}
    int f=0; for(int j=1;j<=n;j++) for(int t=0;t<c[j];t++) {printf("%s%d",f?",":"",j);f=1;} printf(" : %ld %ld\n",T[i].size,T[i].hit); s+=T[i].size;h+=T[i].hit; z+=!T[i].hit; }
  printf("n=%d types %d permutations %ld matches %ld types-without-match %ld\n",n,nt,s,h,z); return 0; }
