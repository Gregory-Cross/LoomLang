/* one FD PROGRAM ARGS...: runs the program and writes "status maxrss_KB user_us system_us" to FD. It is small itself, because Linux counts the
   memory that a process had before its exec as the program's. */
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
extern char **environ;
int main(int n, char **a) {
    (void)n;
    int fd = atoi(a[1]), status;
    struct rusage u;
    pid_t p = fork();
    if (!p) { close(fd); execve(a[2], a + 2, environ); _exit(127); }
    close(0); close(1);
    if (p < 0 || wait4(p, &status, 0, &u) < 0) return 1;
    dprintf(fd, "%d %ld %ld %ld\n", status, u.ru_maxrss, u.ru_utime.tv_sec * 1000000L + u.ru_utime.tv_usec, u.ru_stime.tv_sec * 1000000L + u.ru_stime.tv_usec);
    return 0;
}
