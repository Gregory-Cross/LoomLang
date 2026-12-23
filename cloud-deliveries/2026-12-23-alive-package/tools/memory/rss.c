/* rss PROGRAM ARGS... : run it, print "KB MILLISECONDS EXITCODE" of the child to standard error */
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
int main(int c, char **v) {
  struct rusage u; int s; pid_t p = fork();
  if (!p) { execv(v[1], v + 1); _exit(99); }
  wait4(p, &s, 0, &u);
  fprintf(stderr, "\n%ld %ld %d\n", u.ru_maxrss, u.ru_utime.tv_sec*1000 + u.ru_utime.tv_usec/1000, WIFEXITED(s) ? WEXITSTATUS(s) : -WTERMSIG(s));
  return 0;
}
