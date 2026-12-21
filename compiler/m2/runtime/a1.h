#ifndef LOOM_A1_H
#define LOOM_A1_H
#include "live.h"
#include "a1_nat.h"
#include <stdint.h>
#define A1_LIMIT ((UINT64_C(1)<<62)-1)
#if A1_DEVELOPMENT
#define A1_GUARD(site,...) __VA_ARGS__
#else
#define A1_GUARD(site,...)
#endif

typedef struct { const char *pool; uint64_t formed; } name;
typedef struct { m1_nat n; size_t width,refs; name id; } block;
typedef struct { block *box; size_t index; uint32_t gen; } cell;
typedef struct {
    block *box; cell *holder; uint64_t activation,ordinal,visit;
    uint32_t gen; bool assigned; size_t site;
} ticket;
typedef struct { size_t site; uint64_t visit,ordinal; } producer;
/* One frame. A self tail jump changes number and bound only. The origin, the
   caller and the call are the witness of the ordinary entry, for the return. */
typedef struct activation {
    cell *cells;
    uint64_t number;
    producer origin;
    struct activation *caller;
    size_t call;
    uint64_t bound; /* the commit that bound the present formals */
    size_t level;   /* frames from the root, which is 1 */
} activation;
typedef struct key {
    m1_nat digits; name id; struct key *next;
} key;
typedef enum { ENTRY,LOCAL,LITERAL,CALL,LET,ADD,SUB } operation;
typedef struct {
    const char *occ,*site,*literal;
    operation op;
    size_t left,right,parent,position;
    const char *definition,*callee;
    size_t arity,binding,dest;
    const size_t *args;
    const char *const *formals;
    size_t binder_site;
} node;
typedef struct { uint64_t number; size_t site,offset; } argument_set;
typedef struct {
    const char *subject,*profile,*definition,*binder;
    const node *nodes;
    size_t count,capacity;
    ticket *tickets;
    uint64_t *visits;
    cell *projection;
    argument_set *sets;
    producer *positions;
    size_t set_count,position_count;
} image;
typedef struct { size_t w,c; } pair_t;
typedef enum { PAID,WORK,CONSTRUCTION,HOST,AFTER } outcome;
typedef struct { char *data; size_t length,capacity; bool failed;
#ifdef A1_FAIL_KIND
    size_t *witness;
    unsigned growth;
#endif
} line;
#ifdef A1_FAIL_KIND
#define A1_WATCH(l,r,k) do { if ((k)==A1_FAIL_KIND) (l)->witness=&(r)->observation; } while (0)
#else
#define A1_WATCH(l,r,k) ((void)0)
#endif
typedef struct {
    const image *im;
    const m1_offer *o;
    block **pool,*input;
    key *names;
    cell *result;
    uint64_t prefix,activation,formed,published;
    line pending, fallback;
    bool transport_stop,planted_guard;
    bool controlled; /* the stop was predicted at the depth limit, or scheduled */
    const char *resource,*cause;
    uint64_t accepted;
#ifdef A1_OBSERVE
    size_t current,observation;
#define A1_OBS(r,target,ok) do { \
    ++(r)->observation; \
    fprintf(stderr,"U7 %zu %s %s %llu %d\n",(r)->observation, \
        (r)->im->nodes[(r)->current].site,target,(unsigned long long)(r)->prefix,(ok)?1:0); \
} while (0)
#endif
#ifdef A1_PLANT_NM1X
    uint64_t per_op[2];
#endif
    pair_t spent,latest,sample_cost,sample_spent;
    bool sampled;
#ifdef A1_PLANT_A5
    bool construction_first;
#endif
    outcome stop;
    const char *fault;
    size_t missing,depth,used;
    FILE *sink;
} run;
typedef struct {
    size_t i;
    a1_quote q;
    pair_t request,deficit;
    bool unknown_c,unknown_d,hit;
    bool before; /* a scheduled stop before the quote */
    const char *cause;
    outcome state;
    block *box,*x,*y;
    line reads;
#ifdef A1_PLANT_A17_PAD
    run *trace;
#endif
} event;
const image *a1_image(void);
m1_status a1_root(run *);
bool a1_bind(run *,activation *,size_t);
bool a1_open(run *,activation *,size_t);
bool a1_receive(run *,activation *,size_t,const cell *);
void a1_close(run *,activation *);
void a1_abandon(run *,activation *);
bool a1_return(run *,activation *,size_t);
const char *a1_cell_name(size_t,size_t,bool);
const char *a1_cell_full(size_t,size_t);
bool a1_step(run *,activation *,size_t);
bool a1_tail(run *,activation *,size_t);
bool a1_jump(run *,activation *,size_t);
bool a1_release(run *,activation *,size_t,bool);
bool a1_move(run *,activation *,size_t);
bool a1_project(run *);
bool a1_report(run *,const char *);
void a1_record(run *,activation *,event *,line *);
bool a1_transport(run *,line *);
const char *a1_full(size_t);
const char *a1_empty(size_t,bool);
bool a1_at_least(const char *,size_t);
size_t a1_short(const char *,size_t);
void live_walk(size_t);
#endif
