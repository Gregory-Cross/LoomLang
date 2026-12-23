/* meter OUT ERR prog: fork+exec prog with stdin inherited, wait4; prints exit, own peak RSS (KiB), user+sys s.
   A small parent, so that the peak that Linux carries over an exec is this file's, not Python's. */
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/wait.h>
#include <sys/resource.h>
int main(int c,char **v){ (void)c; int fd=atoi(v[1]); pid_t p=fork();
 if(!p){ close(fd); execv(v[2],v+2); _exit(127);} int s; struct rusage u; wait4(p,&s,0,&u);
 dprintf(fd,"%d %ld %.3f\n",WIFEXITED(s)?WEXITSTATUS(s):-WTERMSIG(s),u.ru_maxrss,u.ru_utime.tv_sec+u.ru_stime.tv_sec+(u.ru_utime.tv_usec+u.ru_stime.tv_usec)/1e6); }
