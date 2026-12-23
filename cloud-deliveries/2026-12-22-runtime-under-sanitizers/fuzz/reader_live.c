/* live.c unchanged, with a way to start its counters again and to look at them. */
#include "live.c"
#include <stdio.h>
void reader_live_reset(void) { c=(counts){.fault=OK_COUNT}; loom_a1_live_line=(line){0}; }
/* NULL, or why the account of owners and blocks does not close. */
const char *reader_live_fault(void) {
    if (c.fault!=OK_COUNT) return evidence[c.fault];
    if (c.allocated!=c.freed) return "blocks allocated and freed differ";
    if (c.final_in!=c.final_out) return "owners acquired and released differ";
    return NULL;
}
