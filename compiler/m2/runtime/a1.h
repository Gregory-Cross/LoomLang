#ifndef LOOM_A1_H
#define LOOM_A1_H
#include "live.h"
#include "a1_nat.h"
#ifdef LOOM_A4
#include "a4_nat.h"
#endif
#include <stdint.h>
#define A1_LIMIT ((UINT64_C(1)<<62)-1)
#if A1_DEVELOPMENT
#define A1_GUARD(site,...) __VA_ARGS__
#else
#define A1_GUARD(site,...)
#endif

/* A program made with LOOM_NOTE writes no record (a1_note.h). The functions that would make a line return here at once. */
#ifdef LOOM_NOTE
#define A1_NO_LINE(...) return __VA_ARGS__
#else
#define A1_NO_LINE(...) ((void)0)
#endif
#ifdef LOOM_A2
/* The label of a pool entry, or the number of a formed content (in E3: of the formation). A constant of the edition has the address of its word in `pool`
   and A1_BUILTIN in `formed`, so it equals no label, whatever the label's text is. */
#define A1_BUILTIN UINT64_MAX
/* The choice `order` and its alternatives, as in the tag of a case below. */
enum { A1_ORDER=1 };
enum { A1_LESS,A1_EQUAL,A1_GREATER };
#endif
#ifdef LOOM_A3
/* In E3 a zero of the catalogue has one name of its own, whatever its label is (S3 A07). The same sign beside a word of the edition. */
#define A1_CANONICAL (UINT64_MAX-1)
#define A1_BUILT_IN 3 /* option, order and truth come first in the table of choices */
#endif
typedef struct { const char *pool; uint64_t formed; } name;
/* One value. A slot of a tuple owns its child, without a ticket. Formation
   fills the slots, and only the release loop empties one. */
typedef enum { PRIVATE,LIVE,DYING,FREED } block_state;
/* What a block holds. A case has one slot, its payload. In E2 the only case is the built-in none. E3 has any, also as the result of a comparison. */
enum { A1_NATURAL,A1_TUPLE,A1_CASE };
typedef struct block {
    size_t refs;        /* the owners. While the block dies, the next slot to release */
    block_state state;
    bool pool,mark;     /* mark: the walk at S1 has met this block */
    unsigned char kind; /* an empty tuple has no slot either, so the slots don't tell */
    struct block *link; /* the next block on the release stack, or on the walk's */
    name id;
    m1_nat n;
    size_t width;       /* what a quote adds for it: a natural's width, 1 for a tuple or a case */
    size_t arity;       /* its slots, 0 for a natural. A width is never a slot count */
#ifdef LOOM_A2
    struct case_tag { size_t choice,number; } tag; /* of a case, else 0: its choice, and which alternative of it. option, order and truth
                                             are the choices 0, 1 and 2, then come the program's own in the byte order of
                                             their names (S3 A03) */
#endif
    struct block *slot[];
} block;
#define A1_POISON (SIZE_MAX/255*221) /* the owners of a freed block, in development */
typedef struct { block *box; size_t index; uint32_t gen; } cell;
typedef struct { size_t site; uint64_t visit,ordinal; } producer;
typedef struct {
    block *box; cell *holder; uint64_t activation,ordinal,visit;
    uint32_t gen; bool assigned; size_t site;
#ifdef LOOM_A3
    uint64_t bound; /* of the value in the binder of a let or an arm: the prefix when it was bound, for the reads of it */
    /* Of a none that an analysis gave by itself: that analysis and its visit, with ordinal 0. Its site, visit and ordinal above are the
       subject's payment, which stands for it (S3 B02). Of the variable of an arm: what gave the subject, and `subject` is the subject's name.
       Such a ticket has the analysis as its site and no ordinal, so it can never pass for a payment. Any other ticket has zeros here. */
    producer origin;
    name subject;
    uint64_t payer; /* of the value of a parameter: the activation in which the argument was paid. Its own is that of the parameter */
#endif
} ticket;
#ifdef LOOM_A3
/* What gave this value. */
#define A1_SOURCE(t) ((t)->origin.site?(t)->origin:(producer){(t)->site,(t)->visit,(t)->ordinal})
/* An analysis whose subject is running, as it was entered. */
typedef struct { size_t site; uint64_t number,visit,prefix; } open_subject;
/* One arm: its alternative, the cell of its variable, and the variable's name. The arms of one analysis exclude each other and can share a cell. */
typedef struct { size_t number,cell; const char *name; } arm;
/* One parameter's place in a head: the tags that it asks for, from outside to inside, and the name and the cell of the variable at the end.
   Without a name the last payload must be the empty tuple. The rules exclude each other and share cells. */
typedef struct { const struct case_tag *tags; size_t depth,cell; const char *name; } pattern;
typedef enum { FITS,NO_CASE,OTHER_TAG,NOT_EMPTY,BROKEN } fit; /* BROKEN: a dead block is on the way, and the fault is set */
#endif
/* One frame. A self tail jump changes number and bound only. The origin, the
   caller and the call are the witness of the ordinary entry, for the return.
   In E4 `call` is the last call of this definition from another one. If that was handed over, the origin
   is still the call that waits for the value. */
typedef struct activation {
    cell *cells;
    uint64_t number;
    producer origin;
    struct activation *caller;
    size_t call;
    uint64_t bound; /* the commit that bound the present formals */
    size_t level;   /* frames from the root, which is 1 */
#ifdef LOOM_A3
    struct activation *inner; /* the frame that this one called. Only `pending` sets it, for itself */
#endif
} activation;
#ifdef LOOM_A4
/* The call that waits for the value of this frame. */
#define A1_WAITING(f) ((f)->origin.site)
#else
#define A1_WAITING(f) ((f)->call)
#endif
typedef struct key {
    m1_nat digits; name id; struct key *next;
} key; /* no image of E3 makes one */
#if defined LOOM_A2 && !defined LOOM_A3
/* The content of a tuple or a case: its kind, a case's tag, how many slots, and
   their names in order. It holds no block, so it outlives the block that it
   first named. */
typedef struct content {
    size_t hash,arity; name id;
    unsigned char kind;
    struct case_tag tag;
    struct content *next; /* in its chain */
    name slot[];
} content;
#endif
#ifdef LOOM_A2
/* CASE has an event in E3 only. In E2 it is known for the report that a profile lacks it. Before TUPLE stand the operations that say more about a
   wrong kind (A1_WRONG_SUM). COMPARE is in edition E3 only. */
typedef enum { ENTRY,LOCAL,LITERAL,CALL,LET,ADD,SUB,COMPARE,
#ifdef LOOM_A4
    MUL,DIVMOD,SHL,SHR,AND,OR,XOR, /* the operations with a row of table E4-b, in the order of a4_op */
#endif
    TUPLE,GET,LENGTH,CASE
#ifdef LOOM_A3
    ,ANALYSIS /* no event. a1_enter and a1_select are its steps */
    ,RULES    /* the root of a definition by rules. No site of the program, and no event. a1_match is its step */
#endif
} operation;
#ifdef LOOM_A4
#define A4_ROW(op) ((op)>=MUL && (op)<=XOR)
#define A4_OP(op) ((a4_op)((op)-MUL))
#endif
/* In E2 every form with children has them in args, in order. */
#define A1_LEFT(p) ((p)->args[0])
#define A1_RIGHT(p) ((p)->args[1])
#define A1_ARITHMETIC(e) ((e)->route==ARITHMETIC)
/* The way of an event through its steps. An operation can have more than one. */
typedef enum { PLAIN,ARITHMETIC,FORMING,WRONG_KIND,IN_RANGE,OUT_OF_RANGE,MEASURED,ORDERED
#ifdef LOOM_A4
    ,PARTED /* an event whose headers give both parts of the price: a division by zero or by a longer number, and zero shifted left */
#endif
} route;
/* From WRONG_KIND on, the quote reads the headers of operands of any kind. A sum or a difference has more to say about a wrong kind. */
#define A1_HEADERS(e) ((e)->route>=WRONG_KIND)
#define A1_WRONG_SUM(e,p) ((e)->route==WRONG_KIND && (p)->op<TUPLE)
/* The quote knows both parts of the price, and nothing is held before both are checked. */
#define A1_PAIRED(e) ((e)->route==FORMING || (e)->route>=MEASURED)
/* A form of slots, whose record shows what each operand adds to the price, also while it waits. */
#ifdef LOOM_A3
#define A1_SLOTTED(op) ((op)==TUPLE || (op)==CASE)
#else
#define A1_SLOTTED(op) ((op)==TUPLE)
#endif
/* The commit makes a block that owns its slots. */
#ifdef LOOM_A4
#define A1_FILLED(e) ((e)->route==FORMING || (e)->route==ORDERED || (e)->divided)
#else
#define A1_FILLED(e) ((e)->route==FORMING || (e)->route==ORDERED)
#endif
#else
typedef enum { ENTRY,LOCAL,LITERAL,CALL,LET,ADD,SUB } operation;
#define A1_LEFT(p) ((p)->left)
#define A1_RIGHT(p) ((p)->right)
#define A1_ARITHMETIC(e) ((e)->x)
#endif
typedef struct {
    const char *occ,*site,*literal;
    operation op;
    size_t left,right,parent,position;
    const char *definition,*callee;
    size_t arity,binding,dest;
    const size_t *args;
    const char *const *formals;
    size_t binder_site;
#ifdef LOOM_A3
    size_t choice,alternative; /* the tag of a written case, as in `case_tag`. Of an analysis: its choice, and how many arms it has. Of the
                                  rules: the parameters, and how many rules there are. Else 0 */
    const arm *arms;           /* in written order. The children of an analysis are the subject, the arms' bodies and the else */
    const pattern *heads;      /* of the rules: head after head in written order, one place for each parameter. The children are the bodies */
#endif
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
#ifdef LOOM_A2
    const size_t *written; /* the literal sites, in the written order of definitions and sites */
    size_t written_count,choice_faults;
    unsigned edition;      /* 2, 3 or 4. The records of 2 and 3 differ in a few spellings */
#endif
#ifdef LOOM_A3
    /* In E3 choice_faults counts every ground that the program has by itself, whatever is offered. An image with one can only
       report. Its nodes are then a plain list, for the selection and the literal roots, and name neither parents nor children. */
    const m1_choice *declared; size_t declared_count; /* as written, to compare the offer with */
    const m1_choice *choices; size_t choice_count;    /* by number: option, order, truth, then the program's own by their bytes */
    const char *const *spoiled; size_t spoiled_count; /* by their bytes: names with more than one declaration, so without a count */
    const char *report[2];                            /* of a sole ground: the text before the program's name, and after it */
    const size_t *first; /* by node, or NULL if no operand is shared: the first of the nodes of one site. It has the site's counter and literal */
    open_subject *subjects; size_t subject_count;     /* for as many as can be open at once */
    const char *screened;                             /* an analysis that is an operand of a primitive, where a run could reach it (S3 B14) */
    const size_t *ruled; size_t ruled_count;          /* the RULES nodes. Their definitions are in the order of their names */
#endif
} image;
typedef struct { size_t w,c; } pair_t;
typedef enum { PAID,WORK,CONSTRUCTION,HOST,AFTER } outcome;
#ifdef LOOM_A4
typedef enum { A4_LIMIT_NONE,A4_LIMIT_QUOTE,A4_LIMIT_ACCOUNT,A4_LIMIT_WIDTH,A4_LIMIT_RECORD,A4_LIMIT_DIGITS } a4_limit_kind;
typedef struct { a4_limit_kind kind; const char *site; uint64_t visit; } a4_limit_note;
/* The one place of the words, for the line with the site and for the last line. */
static inline const char *a4_limit_name(a4_limit_kind k) {
    static const char *const names[]={"","quote capacity","account capacity","number width","record bytes","digit buffer"};
    return names[k];
}
static inline void a4_note(a4_limit_note *n,a4_limit_kind k,const char *site,uint64_t visit) {
    if (n && !n->kind) *n=(a4_limit_note){k,site,visit};
}
#endif
typedef struct { char *data; size_t length,capacity; bool failed;
#ifdef LOOM_A4
    a4_limit_note *limit_note;
    const char *limit_site;
    uint64_t limit_visit;
#endif
#ifdef LOOM_A2
    size_t limit;         /* the most bytes that it may hold, or 0 */
    const char *at_limit; /* the name of the limit that it met, if `over`. A full store has no name */
    bool over;
#endif
#ifdef A1_FAIL_KIND
    size_t *witness;
    unsigned growth;
#endif
#ifdef LOOM_A3
    size_t from,to; /* where the member `stop` of a stop line begins and ends */
    struct { size_t from,to; } part[4]; /* of a stop line: what the line of the payment repeats */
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
#ifdef LOOM_A2
    size_t registered; /* pool holds this many blocks, in the order of their making */
    block **literals;  /* by site */
    bool unmapped;
    block *none;       /* the built-in none, in a profile that has it. Its slot holds the empty tuple */
#ifndef LOOM_A3
    content **contents; /* chains by hash: each tuple of the pool that has a block, and each one formed */
    size_t content_mask,content_count;
#endif
#endif
#ifdef LOOM_A3
    size_t root_faults; /* the grounds that the walks of the roots found */
    struct {            /* the first of them, for its report if it is the only one */
        const char *cause;
        enum { INPUT_ROOT,LITERAL_ROOT,RESERVED_ROOT } kind;
        size_t site,depth,*path; /* entries, from the root to the faulty one */
    } found;
    bool zero;          /* the catalogue has a natural zero */
    size_t open;        /* how many subjects are running */
    size_t called;      /* the site of the last paid call, for the search that follows it */
    size_t low;         /* every ticket below this one has a block, so a search for a free one begins here */
#endif
#ifdef LOOM_A4
    size_t handed;      /* the site of a call that is handed over, until the next definition has it, or 0 */
    producer waiting;   /* and the origin that goes with it */
#endif
#ifndef LOOM_A3
    key *names;
#endif
#ifdef LOOM_A4
    a4_limit_note first_limit;
    block *standing;          /* the zero of n divided by 0, in a program that divides. The pool holds it */
    m1_nat work,construction; /* the grant. A stop that is certified compares it with a power that no machine word holds */
#endif
    cell *result;
    uint64_t prefix,activation,formed,published;
    line pending, fallback;
    bool transport_stop,planted_guard;
    bool controlled; /* the stop was scheduled, or up to edition 3 predicted at the depth limit */
    const char *resource,*cause;
#ifdef LOOM_NOTE
    line answer; /* its text, until the run has closed without a fault */
    struct { size_t site,missing; uint64_t visit; bool before,certified,ordered; } end;
#endif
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
    block *dying; /* the release stack. Between releases it is empty, except after a fault */
    bool closing;
    /* Freed blocks stay until close ends, so a stale holder meets the poison. */
    A1_GUARD(release_account,block *quarantine;
        size_t abandoned,missing_edges,nesting,deepest,stacked,tallest;)
} run;
/* A limit of this build ends the run. A run of E4 is then incomplete: its page allows neither exit 0 nor exit 2 (E4-e). So it ends as one that finds
   no room does, with exit 3, whichever operation met the limit. The editions before end it with exit 2, as they always have. Their answers are frozen. */
#ifdef LOOM_A4
static inline bool a4_limited(run *r,size_t i,a4_limit_kind k) {
    a4_note(&r->first_limit,k,r->im->nodes[i].site,r->im->visits[i]);
    r->resource=a4_limit_name(k);
    return false;
}
#define A1_LIMITED(r,i,k,why) a4_limited(r,i,A4_LIMIT_##k)
#define A4_LINE(r,l,i,v) do { (l)->limit_note=&(r)->first_limit; (l)->limit_site=(r)->im->nodes[i].site; (l)->limit_visit=(v); } while (0)
#else
#define A1_LIMITED(r,i,k,why) fail(r,why)
#define A4_LINE(r,l,i,v) ((void)0)
#endif
#ifdef LOOM_A4
/* The digits of the operands that a pass goes over (E4-b): each range as its first and its last digit in the order of reading. */
#define A4_RANGES 3
typedef struct { unsigned position; a4_sweep sweep; size_t first,last; } digit_range;
typedef struct { size_t count; digit_range at[A4_RANGES]; } digit_pass;
#endif
typedef struct {
    size_t i;
    a1_quote q;
    pair_t request,deficit;
    bool unknown_c,unknown_d;
#ifndef LOOM_A3
    bool hit;
#endif
    bool before; /* a scheduled stop before the quote */
    const char *cause;
    outcome state;
    block *box,*x,*y;
#ifdef LOOM_A2
#ifndef LOOM_A3
    content *fresh; /* reserved for a new content, installed by the commit */
#endif
    route route;
    size_t index; /* the value of a get's index, if the event read it, or the first digit in which a comparison's operands differ */
    bool read;
    bool lined; /* the line of a possible stop is ready */
#endif
    line reads;
#ifdef LOOM_A4
    a4_quote u;
    a4_shift shift;
    bool certified;      /* the work is known to exceed the grant, and no price was formed */
    bool beyond;         /* the headers give the width, so there is no size pass */
    size_t short_lo,short_hi; /* of the widths that the headers allow, what the construction left does not cover. Of a certified stop: 0 or not */
    digit_pass pass[2];  /* of the size pass and of the emission. A comparison has one pass. A sum's emission goes over the same digits as its size pass */
    size_t emitting;     /* which of the two runs */
    size_t wide[2];      /* of a division: the widths of the quotient and the remainder */
    bool divided;        /* the box is the pair of a division */
    block *part[2];      /* its quotient and its remainder, if this event forms them. They are private as the box is, and the commit takes all three */
#endif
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
#ifdef LOOM_A4
bool a1_hand(run *,activation *,size_t,cell *);
bool a1_lost(run *);
void a1_carry(const run *,size_t,const cell *,cell *,size_t);
#endif
bool a1_release(run *,activation *,size_t,bool);
bool a1_live(run *,const block *,const char *,const char *);
#ifdef LOOM_A2
bool a1_live_slot(run *,const block *,size_t,const char *);
#endif
bool a1_move(run *,activation *,size_t);
bool a1_project(run *);
bool a1_report(run *,const char *);
void a1_record(run *,activation *,event *,line *);
#ifdef LOOM_A3
bool a1_extension(run *,const activation *,const node *,const ticket *);
bool a1_enter(run *,activation *,size_t);
int a1_select(run *,activation *,size_t);
bool a1_entered(run *,const activation *,const open_subject *);
bool a1_selected(run *,const activation *,const open_subject *,const ticket *,size_t,const ticket *);
void a1_cut(run *,const activation *,const line *);
int a1_match(run *,activation *,size_t);
fit a1_fits(run *,const pattern *,size_t,block **,size_t *,line *);
bool a1_matched(run *,const activation *,size_t,size_t);
bool a1_unreached(run *,const activation *,size_t);
#endif
bool a1_transport(run *,line *);
const char *a1_full(size_t);
const char *a1_empty(size_t,bool);
bool a1_at_least(const char *,size_t);
size_t a1_short(const char *,size_t);
#ifdef LOOM_A4
bool a4_printable(size_t);
#endif
void live_walk(size_t);
#endif
