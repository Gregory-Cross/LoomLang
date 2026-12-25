#include <string.h>
#include <stdlib.h>
#include <unistd.h>
static char a[1<<16],out[1<<20]; int main(int k,char **v){ long lines=atol(v[1]),n=atol(v[2]); memset(a,'x',sizeof a); char *p=out; for(long i=0;i<lines;++i){ if(p-out>(long)sizeof out-65536){ write(1,out,p-out); p=out; } memcpy(p,a+i%64,n); __asm__ volatile("":::"memory"); p+=n; } write(1,out,p-out); return 0; }
