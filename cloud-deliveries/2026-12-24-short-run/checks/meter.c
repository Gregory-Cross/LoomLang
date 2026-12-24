/* meter OUT PROGRAM ARGS: runs the program and writes seconds, processor seconds, most memory in KB and exit to OUT. Small itself, so its own memory hides nothing. */
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
int main(int n,char **v) { struct timespec a,b; struct rusage u; int s; (void)n; clock_gettime(CLOCK_MONOTONIC,&a); pid_t p=fork(); if (!p) { execv(v[2],v+2); _exit(127); }
 wait4(p,&s,0,&u); clock_gettime(CLOCK_MONOTONIC,&b); FILE *f=fopen(v[1],"w");
 fprintf(f,"%.5f %.5f %ld %d\n",(b.tv_sec-a.tv_sec)+(b.tv_nsec-a.tv_nsec)/1e9,u.ru_utime.tv_sec+u.ru_stime.tv_sec+(u.ru_utime.tv_usec+u.ru_stime.tv_usec)/1e6,u.ru_maxrss,WIFEXITED(s)?WEXITSTATUS(s):-WTERMSIG(s)); return fclose(f); }
