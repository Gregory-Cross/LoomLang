/* A native stand-in for the evaluator: reads the start, writes the file $REC, and does one mishap named by $MODE. */
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/stat.h>
static char b[1 << 16];
static void copy(int in, int out) { ssize_t n; while ((n = read(in, b, sizeof b)) > 0) if (write(out, b, n) != n) _exit(9); }
int main(void) {
  const char *m = getenv("MODE"), *rec = getenv("REC"); if (!m) m = "";
  copy(0, 1 == 0 ? 1 : open("/dev/null", O_WRONLY));
  if (!strcmp(m, "blank words")) { write(2, " \n\t\n", 4); return 2; }
  if (!strcmp(m, "exit 1")) { write(2, "refused: no such member\n", 24); return 1; }
  if (!strcmp(m, "rust")) { write(2, "thread 'main' panicked at src/main.rs:1\n", 40); return 101; }
  copy(open(rec, O_RDONLY), !strcmp(m, "to stderr") ? 2 : 1);
  if (!strcmp(m, "cuts input")) ftruncate(0, 0);
  if (!strcmp(m, "random")) { char s[99]; FILE *u = fopen("/dev/urandom", "rb"); unsigned long x; fread(&x, 8, 1, u);
    /* overwrite the digits of the paid work with others of the same length: the record stays well formed */
    snprintf(s, 99, "%06lu", 100000 + x % 900000); pwrite(1, s, 6, atol(getenv("AT"))); }
  if (!strcmp(m, "daemon")) { if (!fork()) { setsid(); sleep(1); write(1, "late\n", 5); _exit(0); } }
  if (!strcmp(m, "loses its exe")) { rename(getenv("SELF"), getenv("ASIDE")); }
  return 0;
}
