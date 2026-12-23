/* A standalone C-language test, not a Loom build. */
#include <stdio.h>
#define STRING(x) #x
#define CAT(a,b) a ## b
#define GATE(name,body) body
GATE(synthetic,static int f(void) { return CAT(1,2) + 1; })
int main(void) {
  printf("%s %d %d\n",STRING(ticket loom_a1_tickets),f(),__LINE__);
  return 0;
}
