/* run SECONDS [DUMPDIR] < lines. Each line: ID TAB STDIN-FILE TAB PROGRAM TAB ARG ...   Runs PROGRAM with ARGs, one at a time, 4 GB of address space.
   For each: ID TAB EXIT(T = no answer in time, Sn = signal) TAB LENGTH:HASH of stdout TAB first line of stderr TAB the live record (or -). */
#define _GNU_SOURCE
#include <errno.h>
#include <fcntl.h>
#include <poll.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <unistd.h>
int main(int c,char **v) {
    int ms=(int)(atof(v[1])*1000); char *l=0; size_t cap=0; ssize_t k; long serial=0;
    int out=memfd_create("out",MFD_CLOEXEC),err=memfd_create("err",MFD_CLOEXEC);
    while ((k=getline(&l,&cap,stdin))>0) {
        if (l[k-1]=='\n') l[--k]=0;
        char *f[16]; int n=0; for (char *p=l;p && n<15;) { f[n++]=p; p=strchr(p,'\t'); if (p) *p++=0; } f[n]=0;
        if (ftruncate(out,0)||ftruncate(err,0)) return 1;
        lseek(out,0,SEEK_SET); lseek(err,0,SEEK_SET);
        int in=open(f[1],O_RDONLY|O_CLOEXEC),live[2],ready[2]; if (in<0||pipe2(live,O_CLOEXEC)||pipe2(ready,O_CLOEXEC)) { perror(f[1]); return 1; }
        char a[40],b[40]; snprintf(a,40,"LOOM_M1_READY=%d",ready[1]); snprintf(b,40,"LOOM_M2_LIVE=%d",live[1]);
        char lib[4200]="X=0"; if (getenv("RUN_LIB")) snprintf(lib,4200,"LD_LIBRARY_PATH=%s",getenv("RUN_LIB")); /* the folder of the runtime, for cfaults.py */
        char *env[]={"PATH=/usr/bin",a,b,"LOOM_M2_CHALLENGE=00000000000000000000000000000000",lib,"ASAN_OPTIONS=detect_leaks=1:exitcode=99",0};
        fflush(stdout);
        pid_t p=fork();
        if (!p) {
            struct rlimit mem={4ul<<30,4ul<<30},size={1ul<<28,1ul<<28},core={0,0};
            setrlimit(RLIMIT_CORE,&core); setrlimit(RLIMIT_FSIZE,&size);
            if (!getenv("NO_AS")) setrlimit(RLIMIT_AS,&mem);
            dup2(in,0); dup2(out,1); dup2(err,2); fcntl(live[1],F_SETFD,0); fcntl(ready[1],F_SETFD,0);
            execve(f[2],f+2,env); _exit(127);
        }
        close(in); close(live[1]); close(ready[1]);
        int fd=(int)syscall(SYS_pidfd_open,p,0),late=0,s; struct pollfd w={fd,POLLIN,0};
        if (poll(&w,1,ms)==0) { late=1; kill(p,SIGKILL); }
        waitpid(p,&s,0); close(fd);
        char record[8193]; ssize_t r=read(live[0],record,8192); if (r<0) r=0; record[r]=0; for (ssize_t i=0;i<r;i++) if (record[i]=='\n'||record[i]=='\t') record[i]=' ';
        close(live[0]); close(ready[0]);
        off_t size=lseek(out,0,SEEK_END),es=lseek(err,0,SEEK_END); uint64_t h=14695981039346656037u,g=88172645463325252u;
        if (size) { unsigned char *m=mmap(0,size,PROT_READ,MAP_SHARED,out,0); for (off_t i=0;i<size;i++) { h=(h^m[i])*1099511628211u; g=(g+m[i]+1)*0x9E3779B97F4A7C15u; g^=g>>29; }
            if (c>2) { char path[4096]; snprintf(path,4096,"%s/%ld",v[2],serial); FILE *o=fopen(path,"wb"); fwrite(m,1,size,o); fclose(o); } munmap(m,size); }
        else if (c>2) { char path[4096]; snprintf(path,4096,"%s/%ld",v[2],serial); fclose(fopen(path,"wb")); }
        char e[401]; ssize_t q=pread(err,e,es>400?400:es,0); if (q<0) q=0; e[q]=0; for (ssize_t i=0;i<q;i++) { if (e[i]=='\n') { e[i]=0; break; } if (e[i]=='\t') e[i]=' '; }
        if (late) printf("%s\tT",f[0]); else if (WIFSIGNALED(s)) printf("%s\tS%d",f[0],WTERMSIG(s)); else printf("%s\t%d",f[0],WEXITSTATUS(s));
        printf("\t%lld:%016llx%016llx\t%s\t%s\n",(long long)size,(unsigned long long)h,(unsigned long long)g,e,r?record:"-"); ++serial;
    }
    return 0;
}
