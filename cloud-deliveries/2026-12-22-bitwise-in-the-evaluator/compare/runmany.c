/* Runs one program many times without a shell. Usage: runmany PROGRAM
   Request on stdin:  KEY TAB OBSERVER TAB LENGTH LF, then LENGTH bytes (a start).
   Answer on stdout:  EXIT OUTLENGTH ERRLENGTH LF, then both streams. A run ends after 30 s of processor time (exit 137 or 152). */
#define _GNU_SOURCE
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>
extern char **environ;
static void put(int fd, off_t n) { char *p = n ? mmap(0, n, PROT_READ, MAP_SHARED, fd, 0) : 0; if (n) { fwrite(p, 1, n, stdout); munmap(p, n); } }
int main(int argc, char **argv) {
  struct rlimit cpu = {30, 31}; char *line = 0; size_t cap = 0; ssize_t got;
  if (argc != 2) return 2;
  setrlimit(RLIMIT_CPU, &cpu);           /* inherited; this process itself does next to nothing */
  while ((got = getline(&line, &cap, stdin)) > 0) {
    char *key = strtok(line, "\t"), *ob = strtok(0, "\t"), *len = strtok(0, "\n");
    size_t n = strtoul(len, 0, 10); char *doc = malloc(n + 1);
    if (fread(doc, 1, n, stdin) != n) return 3;
    int fd[3]; for (int i = 0; i < 3; i++) fd[i] = memfd_create("run", MFD_CLOEXEC);
    for (size_t k = 0; k < n; ) k += write(fd[0], doc + k, n - k);
    lseek(fd[0], 0, SEEK_SET); free(doc);
    posix_spawn_file_actions_t a; posix_spawn_file_actions_init(&a);
    for (int i = 0; i < 3; i++) posix_spawn_file_actions_adddup2(&a, fd[i], i);
    char *args[] = {argv[1], key, ob, "program-stdin", len, 0}; pid_t pid; int st;
    if (posix_spawn(&pid, argv[1], &a, 0, args, environ)) return 4;
    waitpid(pid, &st, 0); posix_spawn_file_actions_destroy(&a);
    struct stat o, e; fstat(fd[1], &o); fstat(fd[2], &e);
    printf("%d %lld %lld\n", WIFEXITED(st) ? WEXITSTATUS(st) : 128 + WTERMSIG(st), (long long)o.st_size, (long long)e.st_size);
    put(fd[1], o.st_size); put(fd[2], e.st_size); fflush(stdout);
    for (int i = 0; i < 3; i++) close(fd[i]);
  }
  return 0;
}
