/* With HASH set, stdout is given as length:FNV-1a. batch REF PART PARTS [SECONDS] < lines   each line: OBSERVER TAB KEY TAB DOCUMENT. Runs REF once for each line of its part and writes
   INDEX TAB EXIT TAB hex-free stdout with LF -> \x1e TAB stderr first line. No answer after SECONDS: exit is written as T. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <poll.h>
#include <signal.h>
#include <time.h>
#include <sys/wait.h>
#include <fcntl.h>
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec/1e9;}
int main(int c,char**v){ long part=atol(v[2]),parts=atol(v[3]),n=0;double lim=c>4?atof(v[4]):30;char*l=0;size_t cap=0;ssize_t k;fcntl(0,F_SETFD,FD_CLOEXEC);
 while((k=getline(&l,&cap,stdin))>0){ if(n++%parts!=part)continue; if(l[k-1]=='\n')l[--k]=0; char*key=strchr(l,'\t');*key++=0;char*d=strchr(key,'\t');*d++=0;size_t m=strlen(d);
  char size[32];sprintf(size,"%zu",m);int in[2],o[2],e[2];pipe2(in,O_CLOEXEC);pipe2(o,O_CLOEXEC);pipe2(e,O_CLOEXEC);fflush(stdout);
  pid_t p=vfork(); if(!p){dup2(in[0],0);dup2(o[1],1);dup2(e[1],2);execl(v[1],v[1],key,l,"program-stdin",size,(char*)0);_exit(127);}
  close(in[0]);close(o[1]);close(e[1]);signal(SIGPIPE,SIG_IGN);fcntl(in[1],F_SETFL,O_NONBLOCK);size_t w=0;double t=now();int late=0;
  static char*b[2];static size_t bc[2];size_t bn[2]={0,0};struct pollfd f[3]={{o[0],POLLIN},{e[0],POLLIN},{in[1],POLLOUT}};int open=2;
  while(open){int r=poll(f,3,200); if(!late&&now()-t>lim){kill(p,9);late=1;}(void)r;
   if(f[2].fd>=0&&f[2].revents){ssize_t q=write(in[1],d+w,m-w);if(q>0)w+=q;if(w==m||q<0&&!(f[2].revents&POLLOUT)){close(in[1]);f[2].fd=-1;}}
   for(int i=0;i<2;i++)if(f[i].fd>=0&&f[i].revents){if(bc[i]<bn[i]+65536)b[i]=realloc(b[i],bc[i]=2*bc[i]+65536+bn[i]);ssize_t q=read(f[i].fd,b[i]+bn[i],65536);if(q>0)bn[i]+=q;else{close(f[i].fd);f[i].fd=-1;open--;}}}
  if(f[2].fd>=0)close(in[1]);int s;waitpid(p,&s,0);
  printf("%ld\t",n-1);if(late)printf("T");else if(WIFSIGNALED(s))printf("S%d",WTERMSIG(s));else printf("%d",WEXITSTATUS(s));putchar('\t');
  if(getenv("HASH")){unsigned long h=14695981039346656037UL;for(size_t i=0;i<bn[0];i++)h=(h^(unsigned char)b[0][i])*1099511628211UL;if(late)printf("late");else printf("%zu:%016lx",bn[0],h);}else for(size_t i=0;i<bn[0];i++)putchar(b[0][i]=='\n'?0x1e:b[0][i]);putchar('\t');for(size_t i=0;i<bn[1]&&b[1][i]!='\n';i++)putchar(b[1][i]);putchar('\n');}
 return 0;}
