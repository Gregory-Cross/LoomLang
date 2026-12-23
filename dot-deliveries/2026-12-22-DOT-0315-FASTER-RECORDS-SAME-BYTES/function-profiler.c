/* Scratch-only ordinary performance instrumentation. Built separately without
   instrumentation; emits to a private local file, never Loom's streams. */
#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <time.h>
#define NI __attribute__((no_instrument_function))
#define STACK 8192
#define SLOTS 4096
struct frame { uintptr_t fn; uint64_t entry, start, children; };
struct stat { uintptr_t fn; uint64_t calls, self, inclusive; };
static struct frame stack[STACK];
static struct stat table[SLOTS];
static unsigned depth, suppressed, maximum, faults;
static NI uint64_t ns(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC,&t)) {++faults; return 0;}
    return (uint64_t)t.tv_sec*UINT64_C(1000000000)+(uint64_t)t.tv_nsec;
}
void NI __cyg_profile_func_enter(void *fn, void *caller) {
    (void)caller;
    uint64_t entry=ns();
    if (depth==STACK || suppressed) {++faults;++suppressed;return;}
    struct frame *f=&stack[depth++];
    f->fn=(uintptr_t)fn;f->entry=entry;f->children=0;
    if (depth>maximum) maximum=depth;
    f->start=ns();
}
void NI __cyg_profile_func_exit(void *fn, void *caller) {
    (void)caller;
    uint64_t end=ns();
    if (suppressed) {--suppressed;return;}
    if (!depth) {++faults;return;}
    struct frame frame=stack[--depth];
    if (frame.fn!=(uintptr_t)fn || end<frame.start) {++faults;return;}
    uint64_t inc=end-frame.start;
    uint64_t self=inc>=frame.children?inc-frame.children:0;
    if (inc<frame.children) ++faults;
    unsigned i=(unsigned)((frame.fn>>3)&(SLOTS-1));
    unsigned tries=0;
    while (table[i].fn && table[i].fn!=frame.fn && tries<SLOTS) { i=(i+1)&(SLOTS-1); ++tries; }
    if (tries>=SLOTS) ++faults;
    else {
        table[i].fn=frame.fn; ++table[i].calls;
        table[i].self+=self;table[i].inclusive+=inc;
    }
    uint64_t done=ns();
    if (depth && done>=frame.entry) stack[depth-1].children+=done-frame.entry;
}
static NI __attribute__((destructor)) void finish(void) {
    FILE *f=fopen("function-times.tsv","w");
    if (!f) return;
    fprintf(f,"faults\t%u\tdepth\t%u\tmax_depth\t%u\n",faults,depth,maximum);
    for (unsigned i=0;i<SLOTS;++i)
        if(table[i].fn) fprintf(f,"%llx\t%llu\t%llu\t%llu\n",
        (unsigned long long)table[i].fn,(unsigned long long)table[i].calls,
        (unsigned long long)table[i].self,(unsigned long long)table[i].inclusive);
    fclose(f);
}
