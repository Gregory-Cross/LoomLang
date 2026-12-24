#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
/* m FILE PROGRAM ARGS : runs the program and writes its processor seconds and most memory in KB into FILE */
int main(int c, char **a){ pid_t p=fork(); if(!p){execv(a[2],a+2);_exit(127);} int s; struct rusage u; wait4(p,&s,0,&u);
 FILE*f=fopen(a[1],"w"); fprintf(f,"%f %ld",u.ru_utime.tv_sec+u.ru_stime.tv_sec+(u.ru_utime.tv_usec+u.ru_stime.tv_usec)/1e6,u.ru_maxrss); fclose(f); return WIFEXITED(s)?WEXITSTATUS(s):99; }
