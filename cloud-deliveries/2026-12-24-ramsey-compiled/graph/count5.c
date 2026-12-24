#include <stdio.h>
/* stdin: repeated records: n then n hex masks. Visits every five-set, no pruning. */
int main(){int n;while(scanf("%d",&n)==1){unsigned long long m[64];for(int i=0;i<n;i++)scanf("%llx",m+i);
long t=0,R=0,B=0;
#define E(x,y) ((int)(m[x]>>y&1))
for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)for(int c=b+1;c<n;c++)for(int d=c+1;d<n;d++)for(int e=d+1;e<n;e++){
int s=E(a,b)+E(a,c)+E(a,d)+E(a,e)+E(b,c)+E(b,d)+E(b,e)+E(c,d)+E(c,e)+E(d,e);t++;R+=s==10;B+=s==0;}
printf("%ld %ld %ld\n",t,R,B);}}
