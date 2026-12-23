/* The static printers of a1_records.c, reached by including the unchanged unit. Its a1_bit gets another name: the driver has its own. */
#define a1_bit runtime_a1_bit
#include "m1_records.c"
#undef a1_bit
#include "nat_driver.h"
/* The text without its end mark. The caller frees it. */
char *t_remaining(const char *s,size_t spent,size_t *n,const char **fault) {
    line l={0}; run r={0};
    remaining(&l,&r,s,spent);
    *fault=r.fault; *n=l.length;
    return l.data;
}
char *t_integer(size_t v,size_t *n) { line l={0}; integer(&l,v); *n=l.length; return l.data; }
