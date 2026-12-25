#include <unistd.h>
#include <stdio.h>
static char b[1<<20]; int main(void){ unsigned long n=0; long k; while((k=read(0,b,sizeof b))>0) n+=k; printf("%lu\n",n); return 0; }
