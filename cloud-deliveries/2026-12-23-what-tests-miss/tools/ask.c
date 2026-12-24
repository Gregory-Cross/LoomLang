/* ask EVALUATOR SECONDS ENOUGH < LIST : runs the evaluator on many documents, one child at a time, and compares.
   One line of LIST: name TAB observer TAB key TAB path of the document TAB path of the record due, or - TAB exit due.
   One line of answer for each run that doesn't match: name TAB observer TAB exit (-1 for no end in time, -signal) TAB same-output? TAB words on standard error? TAB mark
   mark is 1 if standard error holds the byte 1 (the probe of bank_ml.py). With ENOUGH = 0 the marks of all runs are told instead. */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
extern char **environ;
static char *whole(const char *p, size_t *n) {
    int f=open(p,O_RDONLY); struct stat s; if (f<0 || fstat(f,&s)) { perror(p); exit(9); }
    *n=(size_t)s.st_size; char *b=malloc(*n+1); size_t k=0; while (k<*n) { ssize_t r=read(f,b+k,*n-k); if (r<=0) exit(9); k+=(size_t)r; } close(f); return b;
}
int main(int c, char **v) {
    if (c!=4) return 9;
    double seconds=atof(v[2]); long enough=atol(v[3]), bad=0; char *l=NULL; size_t cap=0; char last[4096]="";
    struct rlimit as={2ul<<30,2ul<<30}; setrlimit(RLIMIT_AS,&as);
    char *buf=malloc(1<<20);
    while (getline(&l,&cap,stdin)>0) {
        char *f[6]; int k=0; for (char *p=strtok(l,"\t\n"); p && k<6; p=strtok(NULL,"\t\n")) f[k++]=p;
        if (k!=6) return 9;
        size_t need=0; char *due=strcmp(f[4],"-")?whole(f[4],&need):calloc(1,1); int doc=open(f[3],O_RDONLY); struct stat s; if (doc<0 || fstat(doc,&s)) return 9;
        char size[32]; sprintf(size,"%lld",(long long)s.st_size); char *argv[]={v[1],f[2],f[1],"program-stdin",size,NULL};
        int o[2],e[2]; if (pipe2(o,O_CLOEXEC) || pipe2(e,O_CLOEXEC)) return 9;
        posix_spawn_file_actions_t a; posix_spawn_file_actions_init(&a); posix_spawn_file_actions_adddup2(&a,doc,0); posix_spawn_file_actions_adddup2(&a,o[1],1); posix_spawn_file_actions_adddup2(&a,e[1],2);
        pid_t pid; if (posix_spawn(&pid,v[1],&a,NULL,argv,environ)) return 9;
        posix_spawn_file_actions_destroy(&a); close(o[1]); close(e[1]); close(doc);
        struct timespec t0,t; clock_gettime(CLOCK_MONOTONIC,&t0); struct pollfd w[2]={{o[0],POLLIN,0},{e[0],POLLIN,0}}; size_t got=0; int same=1, words=0, mark=0, late=0;
        while (w[0].fd>=0 || w[1].fd>=0) {
            clock_gettime(CLOCK_MONOTONIC,&t); double left=seconds-(double)(t.tv_sec-t0.tv_sec)-(double)(t.tv_nsec-t0.tv_nsec)/1e9;
            if (left<=0) { late=1; kill(pid,SIGKILL); break; }
            if (poll(w,2,(int)(left*1000)+1)<0 && errno!=EINTR) return 9;
            for (int i=0;i<2;++i) if (w[i].fd>=0 && w[i].revents) {
                ssize_t r=read(w[i].fd,buf,1<<20); if (r<=0) { w[i].fd=-1; continue; }
                if (i) { words=1; if (memchr(buf,1,(size_t)r)) mark=1; }
                else { if (got+(size_t)r>need || memcmp(due+got,buf,(size_t)r)) same=0; got+=(size_t)r; }
            }
        }
        close(o[0]); close(e[0]); int st; waitpid(pid,&st,0); if (got!=need) same=0;
        int code=late?-1:WIFEXITED(st)?WEXITSTATUS(st):-WTERMSIG(st)-1; free(due);
        if (enough==0) { if (mark) { printf("%s\t%s\n",f[0],f[1]); if (++bad==3) return 0; } continue; }
        int fine=code==atoi(f[5]) && same && !(code==2 && !words);
        if (!fine && strcmp(last,f[0])) { printf("%s\t%s\t%d\t%d\t%d\t%d\n",f[0],f[1],code,same,words,mark); strncpy(last,f[0],4095); if (++bad>=enough) return 0; }
    }
    return 0;
}
