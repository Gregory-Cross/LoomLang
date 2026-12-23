/* The harness of card 0291. Each side is one text of a1_runtime.c with its own statics, compiled through side.c. */
#ifndef HARNESS_H
#define HARNESS_H
#include "a1.h"
enum { MOST=4096 };
/* What one run of the check left behind, all of it: the cause, the path at the fault, and what every label was resolved to. */
typedef struct {
    const char *fault,*resource;
    bool ok,unmapped,zero;
    size_t offered,n,slots,literals,reserved;
    size_t *entry,*next,*above,*literal,*reserve; int *state;
    size_t height[3],bad; /* of the ordered indexes, if the side has them */
} seen;
typedef struct { size_t texts,text_bytes,values,limbs,slots,descriptors,descriptor_bytes,hashed; } tally;
typedef void side_check(const image *,const m1_offer *,seen *);
typedef m1_status side_run(const m1_offer *,FILE *,const char **);
void today_check(const image *,const m1_offer *,seen *);
void new_check(const image *,const m1_offer *,seen *);
m1_status today_run(const m1_offer *,FILE *,const char **);
m1_status new_run(const m1_offer *,FILE *,const char **);
extern tally counted;
extern long allocations,fail_at,held;
extern double phase[8]; /* seconds: storage and numerals, labels, handles, walk, the rest */
void *counted_calloc(size_t,size_t); void *counted_malloc(size_t); void counted_free(void *);
extern const image *the_image;
extern char made[1<<16]; /* what a1_root saw: the pool in the order of its making */
extern int quiet;
#endif
