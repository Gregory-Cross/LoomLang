/* How deep a run goes. `a1_root` and `main` are wrapped by the linker (--wrap); a stub before each function that generated code calls notes the least rsp (stubs.s).
   Before a1_root the stack below is filled with a pattern, afterwards the lowest changed byte is sought. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#define ROOM (1u<<20)
uint64_t rev_low=UINT64_MAX,rev_root; /* least rsp at a stub's entry; rsp at a1_root's entry */
int rev_enter(void *); int __real_main(int,char **);
static uint64_t rootlow,mainlow=UINT64_MAX,mainrsp;
#define FILL() __asm__ volatile("lea -256(%%rsp),%%rdi\n mov %0,%%rcx\n mov $0x5a5a5a5a5a5a5a5a,%%rax\n std\n rep stosq\n cld"::"r"((uint64_t)ROOM/8):"rdi","rcx","rax","memory","cc")
static __attribute__((noinline)) uint64_t lowest(uint64_t top) { uint64_t *p=(uint64_t *)((top-256-ROOM+512)&~7ull); while ((uint64_t)p<top-256 && *p==0x5a5a5a5a5a5a5a5aull) ++p; return (uint64_t)p; }
int __wrap_a1_root(void *r) {
    uint64_t sp; __asm__ volatile("mov %%rsp,%0":"=r"(sp));
    uint64_t l=lowest(mainrsp); if (l<mainlow) mainlow=l;
    FILL(); int s=rev_enter(r); rootlow=lowest(sp); return s; }
int __wrap_main(int c,char **v) {
    __asm__ volatile("mov %%rsp,%0":"=r"(mainrsp));
    FILL(); int s=__real_main(c,v); uint64_t l=lowest(mainrsp); if (l<mainlow) mainlow=l; if (rootlow && rootlow<mainlow) mainlow=rootlow;
    char n[4096]; snprintf(n,sizeof n,"%s.water",v[0]); FILE *f=fopen(n,"w");
    if (f) { fprintf(f,"%llu %llu %llu %llu %llu\n",(unsigned long long)rev_root,(unsigned long long)rev_low,(unsigned long long)rootlow,(unsigned long long)mainrsp,(unsigned long long)mainlow); fclose(f); }
    return s; }
