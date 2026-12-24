#define _GNU_SOURCE
#include <sys/types.h>
#include <sys/wait.h>
#include <sys/resource.h>
#include <unistd.h>
#include <stdio.h>
#include <stdlib.h>
#include <errno.h>
#include <signal.h>
static volatile sig_atomic_t child;
static void alarmed(int signum) { (void)signum; if(child>0) kill(child,SIGKILL); }
int main(int argc,char **argv) {
 if(argc!=3)return 126;
 pid_t p=fork();
 if(p<0)return 126;
 if(!p){execl(argv[2],argv[2],(char*)0);_exit(127);}
 child=p; signal(SIGALRM,alarmed);alarm(20);
 int s;struct rusage ru;pid_t z;
 do{z=wait4(p,&s,0,&ru);}while(z<0&&errno==EINTR);
 alarm(0);if(z<0)return 126;
 FILE*f=fopen(argv[1],"w");if(!f)return 126;
 fprintf(f,"%ld\n",ru.ru_maxrss);fclose(f);
 return WIFEXITED(s)?WEXITSTATUS(s):128+WTERMSIG(s);
}
