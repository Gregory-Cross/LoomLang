/* Where is the time? A sampler for either side: LD_PRELOAD=prof.so PROF_OUT=FILE. Every tick of CPU time it notes the instruction pointer; at the end it writes counts by address. */
#define _GNU_SOURCE
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/time.h>
#include <ucontext.h>
#include <unistd.h>
static unsigned long at[1<<17]; static volatile unsigned n;
static void tick(int s,siginfo_t *i,void *u) { (void)s;(void)i; unsigned k=n; if (k<(1u<<17)) { at[k]=(unsigned long)((ucontext_t *)u)->uc_mcontext.gregs[REG_RIP]; n=k+1; } }
static void set(long us) { struct itimerval t={{0,us},{0,us}}; setitimer(ITIMER_PROF,&t,NULL); }
__attribute__((constructor)) static void begin(void) { struct sigaction a={0}; a.sa_sigaction=tick; a.sa_flags=SA_SIGINFO|SA_RESTART; sigaction(SIGPROF,&a,NULL); set(1000); }
__attribute__((destructor)) static void end(void) {
    set(0); const char *p=getenv("PROF_OUT"); FILE *f=p?fopen(p,"a"):NULL; if (!f) return;
    FILE *m=fopen("/proc/self/maps","r"); char l[512]; while (m && fgets(l,sizeof l,m)) fprintf(f,"M %s",l);
    for (unsigned k=0;k<n;++k) fprintf(f,"%lx\n",at[k]);
    fclose(f); }
