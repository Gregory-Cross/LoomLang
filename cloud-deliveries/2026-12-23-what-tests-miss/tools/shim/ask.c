/* Runs compiled programs one after the other, with no more than a fork for each.   ask SECONDS LIBRARY_FOLDER < lines "image TAB file of the offer"
   For each line: four 32-bit numbers (exit, or -1 without an end in time, -2 for a signal; the lengths of output, words and live record), then those bytes. */
#define _GNU_SOURCE
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#define MOST (64<<20)
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+t.tv_nsec/1e9; }
int main(int n,char **a) {
    static char line[9000],*got[2]; size_t room[2]={0,0};
    double seconds=n>2?atof(a[1]):5; char lib[4200],ready[64],live[64],more[4200]; snprintf(lib,sizeof lib,"LD_LIBRARY_PATH=%s",a[2]);
    const char *prefix=getenv("GCOV_PREFIX"); snprintf(more,sizeof more,"GCOV_PREFIX=%s",prefix?prefix:"");
    while (fgets(line,sizeof line,stdin)) {
        char *offer=strchr(line,'\t'); if (!offer) return 1; *offer++=0; offer[strcspn(offer,"\n")]=0;
        int o[2],e[2],r[2],l[2]; if (pipe2(o,O_CLOEXEC) || pipe2(e,O_CLOEXEC) || pipe2(r,O_CLOEXEC) || pipe2(l,O_CLOEXEC)) return 1;
        snprintf(ready,sizeof ready,"LOOM_M1_READY=%d",r[1]); snprintf(live,sizeof live,"LOOM_M2_LIVE=%d",l[1]);
        char *env[]={"PATH=/usr/bin",ready,live,"LOOM_M2_CHALLENGE=00000000000000000000000000000000",lib,prefix?more:NULL,NULL};
        pid_t p=fork();
        if (!p) {
            struct rlimit m={(rlim_t)2<<30,(rlim_t)2<<30},z={0,0}; setrlimit(RLIMIT_AS,&m); setrlimit(RLIMIT_CORE,&z);
            int in=open(offer,O_RDONLY); dup2(in,0); dup2(o[1],1); dup2(e[1],2); fcntl(r[1],F_SETFD,0); fcntl(l[1],F_SETFD,0);
            char *args[]={line,NULL}; execve(line,args,env); _exit(127);
        }
        close(o[1]); close(e[1]); close(r[1]); close(l[1]);
        size_t have[2]={0,0}; struct pollfd f[2]={{o[0],POLLIN,0},{e[0],POLLIN,0}}; double end=now()+seconds; int out=0,open=2;
        while (open && !out) {
            double left=end-now(); if (left<=0 || poll(f,2,(int)(left*1000)+1)<0) { out=1; break; }
            for (int i=0;i<2;++i) if (f[i].fd>=0 && f[i].revents) {
                if (room[i]-have[i]<65536) { room[i]=room[i]?2*room[i]:1<<17; got[i]=realloc(got[i],room[i]); if (!got[i]) return 1; }
                ssize_t k=read(f[i].fd,got[i]+have[i],65536);
                if (k<=0) { f[i].fd=-1; --open; } else if ((have[i]+=k)>MOST) out=1;
            }
        }
        if (out) kill(p,SIGKILL);
        int s; waitpid(p,&s,0); char rec[8192]; fcntl(l[0],F_SETFL,O_NONBLOCK); ssize_t k=read(l[0],rec,sizeof rec); if (k<0) k=0;
        close(o[0]); close(e[0]); close(r[0]); close(l[0]);
        int head[4]={out?-1:WIFEXITED(s)?WEXITSTATUS(s):-2,(int)have[0],(int)have[1],(int)k};
        fwrite(head,4,4,stdout); fwrite(got[0],1,have[0],stdout); fwrite(got[1],1,have[1],stdout); fwrite(rec,1,k,stdout); fflush(stdout);
        if (out) { fflush(stdout); }
    }
    return 0;
}
