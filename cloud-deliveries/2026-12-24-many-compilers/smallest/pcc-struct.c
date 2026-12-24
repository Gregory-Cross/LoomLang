/* C11 6.5.16: the value of an assignment is that of the left side after it. So this prints 7 7. */
#include <stdio.h>
typedef struct { long a,b,c; } three;
typedef struct { long before[4]; three t; } event;
static three f(long x) { return (three){x,8,9}; }
static long g(event *e) { long w; w=(e->t=f(7)).a; return w; }
int main(void) { event e={0}; long w=g(&e); printf("%ld %ld\n",w,e.t.a); return 0; }
