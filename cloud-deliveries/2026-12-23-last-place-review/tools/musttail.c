/* Can this compiler turn a call of another function in last place into a jump at -O0? Two functions with the shape of a definition, a million turns.
   gcc -std=c11 -O0 -fno-inline musttail.c -o musttail && ./musttail     prints "grown 0" if yes. An error at compile time means no. */
#include <stdio.h>
#include <stdbool.h>
#include <stddef.h>
typedef struct { void *box; size_t index; unsigned gen; } cell;
static char *low;
static bool f(void *r,void *caller,size_t call,cell *pass);
static __attribute__((noinline)) bool g(void *r,void *caller,size_t call,cell *pass) {
    char here; if (!low || &here<low) low=&here;
    if (!call) return true;
    __attribute__((musttail)) return f(r,caller,call-1,pass);
}
static __attribute__((noinline)) bool f(void *r,void *caller,size_t call,cell *pass) {
    volatile char frame[200]; frame[0]=0; (void)frame;
    if (!call) return true;
    __attribute__((musttail)) return g(r,caller,call-1,pass);
}
int main(void) {
    cell pass[4]={{0}};
    bool one=g(NULL,NULL,2,pass); char *first=low; low=NULL;
    bool two=g(NULL,NULL,1000000,pass);
    printf("grown %td\n",first-low); return !(one && two && first==low);
}
