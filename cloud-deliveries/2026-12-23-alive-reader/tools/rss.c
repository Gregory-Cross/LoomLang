#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
int main(int c,char**v){struct rusage u;int s;pid_t p=fork();if(!p){execv(v[1],v+1);_exit(9);}wait4(p,&s,0,&u);fprintf(stderr,"%ld\n",u.ru_maxrss);return WEXITSTATUS(s);}
