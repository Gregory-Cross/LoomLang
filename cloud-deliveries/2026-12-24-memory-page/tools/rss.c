/* Runs argv[1..], then writes the child's own peak resident KiB to standard error. A direct child of Python shows Python's peak. */
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <unistd.h>
int main(int c, char **v) { int s; struct rusage u; pid_t p = fork(); if (!p) { execv(v[1], v + 1); _exit(127); }
  wait4(p, &s, 0, &u); fprintf(stderr, "\nRSS %ld\n", u.ru_maxrss); return WIFEXITED(s) ? WEXITSTATUS(s) : 128; }
