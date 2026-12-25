#include "a1.h"
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <io.h>

/* A site can run many times, so no bound on the written sites bounds the
   spend. Each event checks its own sum before the affordability test. A sum
   past size_t is the fault account capacity, never a cut. Grants stay
   decimal, and a grant past size_t affords every sum that passes the check. */
_Static_assert(sizeof(size_t)==8,"A1 target");
static size_t clamped(const char *s) {
    size_t n=0;
    for (;*s;++s) {
        unsigned d=(unsigned)(*s-'0');
        if (n>(SIZE_MAX-d)/10) return SIZE_MAX;
        n=n*10+d;
    }
    return n;
}
bool a1_at_least(const char *s,size_t v) { return clamped(s)>=v; }
size_t a1_short(const char *s,size_t v) {
    size_t n=clamped(s);
    return v>n ? v-n : 0;
}
static bool fail(run *r,const char *why) { r->fault=why; return false; }
static const char memory_guard[]="memory guard",stack_guard[]="stack guard";
/* Faults that name an activation. After a jump one cell can hold a ticket of
   an earlier activation of the same frame. */
static bool fail_numbers(run *r,const char *what,const char *where,uint64_t frame,const char *other,uint64_t n) {
    static char diagnostic[320]={1};
    int size=snprintf(diagnostic,sizeof diagnostic,"%s %s frame %llu %s %llu",what,where,
                      (unsigned long long)frame,other,(unsigned long long)n);
    return fail(r,size>0 && (size_t)size<sizeof diagnostic?diagnostic:what);
}
static bool jumped(const activation *f) { return f->bound>f->origin.ordinal; }
/* The printed names carry the words full destination. Keep the name alone. */
static const char *cell_name(const activation *f,size_t i) {
    return a1_cell_full(f->call,i)+sizeof "full destination";
}
static const char *block_name(char *out,size_t n,const block *b) {
#ifdef LOOM_A2
    if (b->id.pool && b->id.formed==A1_BUILTIN) snprintf(out,n,"builtin %s",b->id.pool);
    else
#endif
#ifdef LOOM_A3
    if (b->id.pool && b->id.formed==A1_CANONICAL) snprintf(out,n,"canonical %s",b->id.pool);
    else
#endif
    if (b->id.pool) snprintf(out,n,"pool %s",b->id.pool);
    else snprintf(out,n,"formed %llu",(unsigned long long)b->id.formed);
    return out;
}
/* The fault of a holder: an empty slot, or a block that is not live. Only the
   development build keeps the header of a freed block, so only it reads the name. */
static bool fail_holder(run *r,const block *b,const char *holder,const char *use) {
    if (r->fault) return false; /* the first diagnostic stays */
    static char diagnostic[384]={1};
    char text[96];
    const char *which="";
    (void)text;
    A1_GUARD(dead_name,if (b) which=block_name(text,sizeof text,b);)
    snprintf(diagnostic,sizeof diagnostic,"%s%s%s in %s, %s",b?"dead block":"no block",*which?" ":"",which,holder,use);
    return fail(r,diagnostic);
}
/* The live check. It comes before every count, transfer and read of a block. */
static bool live(const block *b) { return b->state==LIVE && b->refs; }
bool a1_live(run *r,const block *b,const char *holder,const char *use) {
    return live(b) || fail_holder(r,b,holder,use);
}
#ifdef LOOM_A2
/* The same check of the block in a slot, before the printer reads it or a commit retains it. */
bool a1_live_slot(run *r,const block *t,size_t i,const char *use) {
    const block *b=t->slot[i];
    if (b && live(b)) return true;
    char text[96],holder[192];
    snprintf(holder,sizeof holder,"slot %zu of %s",i,block_name(text,sizeof text,t));
    return fail_holder(r,b,holder,use);
}
#endif
/* A fresh block is private and has no owner. Its first acquisition makes it live. */
static block *allocate_block(size_t slots) {
    if (slots>(PTRDIFF_MAX-sizeof(block))/sizeof(block *)) return NULL;
    block *b=calloc(1,sizeof *b+slots*sizeof *b->slot);
    if (b) live_allocated();
    if (b) b->arity=slots;
    return b;
}
/* The one place where a block ends. No slot of it is released here. */
static void expire(run *r,block *b) {
    (void)r;
    m1_nat_clear(&b->n);
    live_freed();
    A1_GUARD(quarantine,b->state=FREED; b->refs=A1_POISON; b->link=r->quarantine; r->quarantine=b; b=NULL;)
    free(b);
}
/* The slots of a private block are borrowed. A dying block has no owner either,
   so the state decides. */
static void discard(run *r,block *b) { if (b && b->state==PRIVATE) expire(r,b); }
/* The last owner is gone. A block with slots waits on the release stack. Its
   count, now 0, is the next slot to release. */
static void died(run *r,block *b) {
    if (!b->arity) { expire(r,b); return; }
    b->state=DYING; b->link=r->dying; r->dying=b;
    A1_GUARD(stack_push,if (++r->stacked>r->tallest) r->tallest=r->stacked;)
}
/* The class of a release belongs to the block whose slot it is. */
static void count_slot(const run *r,const block *t) {
    if (t->pool) { if (r->closing) live_pool_close(); else live_pool_release(); }
    else if (r->closing) live_backstop();
    else live_release();
}
static bool fail_slot(run *r,const block *t,size_t i,const block *b) {
    char text[96],holder[192];
    snprintf(holder,sizeof holder,"slot %zu of %s, cursor %zu",i,block_name(text,sizeof text,t),t->refs);
    return fail_holder(r,b,holder,"release");
}
/* Release the slots of every dying block, depth first, in slot order. The stack
   lies in the dying blocks, so this neither recurses nor allocates. A fault
   leaves the slot, the cursor and the stack as they are, for the walk and the
   drain. During close a bad slot is cleared where it is met. */
static bool release_slots(run *r) {
    while (r->dying) {
        block *t=r->dying;
        size_t i=t->refs;
        if (i==t->arity) {
            r->dying=t->link;
            A1_GUARD(stack_pop,--r->stacked;)
            expire(r,t);
            continue;
        }
        block *b=t->slot[i];
        if (!b || !live(b)) {
            if (!r->fault) fail_slot(r,t,i,b);
            if (!r->closing) return false;
            A1_GUARD(abandoned_slot,if (b) ++r->abandoned;)
            t->slot[i]=NULL; ++t->refs;
            continue;
        }
        t->slot[i]=NULL; ++t->refs;
        count_slot(r,t);
        if (!--b->refs) died(r,b);
    }
    return true;
}
/* One release. The caller has checked the block, counted the release and
   cleared the holder. */
static bool drop(run *r,block *b) {
    bool released=true;
    A1_GUARD(release_enter,if (++r->nesting>r->deepest) r->deepest=r->nesting;)
    if (!--b->refs) { died(r,b); released=release_slots(r); }
    A1_GUARD(release_leave,--r->nesting;)
    return released;
}
#ifndef LOOM_A3 /* E3 numbers the values that it forms, and looks nothing up */
static key *make_key(const m1_nat *n,name id) {
    key *k=calloc(1,sizeof *k);
    if (!k) return NULL;
    if (m1_nat_copy(&k->digits,n)!=NAT_OK) { free(k); return NULL; }
    k->id=id;
    return k;
}
static void forget(key *k) {
    if (k) { m1_nat_clear(&k->digits); free(k); }
}
static key *lookup(run *r,const m1_nat *n) {
    for (key *k=r->names;k;k=k->next)
        if (!nat_compare(&k->digits,n)) return k;
    return NULL;
}
#endif
#ifdef LOOM_A2
static size_t mixed(size_t h,size_t x) { return (h^x)*UINT64_C(1099511628211); }
static size_t text_hash(const char *s) {
    size_t h=UINT64_C(14695981039346656037);
    for (;*s;++s) h=mixed(h,(unsigned char)*s);
    return h^(h>>32);
}
#ifndef LOOM_A3
/* The index of contents (S2 2.2). A hash chooses the chain, and only an equal kind, tag and arity and equal names in order decide. So a
   case never takes the name of a tuple with the same slot, nor that of a case with another tag. The offer has each label once, so a pool name is the address of its text. */
static bool same_name(name a,name b) { return a.pool==b.pool && a.formed==b.formed; }
static size_t slots_hash(const block *b) {
    size_t h=b->arity;
    h=mixed(mixed(mixed(h,b->kind),b->tag.choice),b->tag.number);
    for (size_t j=0;j<b->arity;++j) {
        name n=b->slot[j]->id;
        h=mixed(h,n.pool?text_hash(n.pool):(size_t)n.formed);
    }
    return h^(h>>32);
}
static content *find_content(const run *r,const block *b,size_t hash) {
    for (content *c=r->contents[hash&r->content_mask];c;c=c->next) {
        size_t j=0;
        if (c->hash!=hash || c->arity!=b->arity) continue;
        if (c->kind!=b->kind || c->tag.choice!=b->tag.choice || c->tag.number!=b->tag.number) continue;
        while (j<c->arity && same_name(c->slot[j],b->slot[j]->id)) ++j;
        if (j==c->arity) return c;
    }
    return NULL;
}
/* Room for one content more, private until it is installed. A larger table is taken here too, before any commit. If there is no
   storage for it, the old one stays: its chains grow, and the answers are the same. */
static content *reserve_content(run *r,const block *b,size_t hash) {
    if (b->arity>(PTRDIFF_MAX-sizeof(content))/sizeof(name)) return NULL;
    content *c=calloc(1,sizeof *c+b->arity*sizeof *c->slot);
    if (!c) return NULL;
    c->hash=hash; c->arity=b->arity; c->kind=b->kind; c->tag=b->tag;
    for (size_t j=0;j<b->arity;++j) c->slot[j]=b->slot[j]->id;
    size_t mask=2*r->content_mask+1;
    if (r->content_count<=r->content_mask || mask>=PTRDIFF_MAX/sizeof(content *)) return c;
    content **larger=calloc(mask+1,sizeof *larger);
    if (!larger) return c;
    for (size_t i=0;i<=r->content_mask;++i)
        for (content *k=r->contents[i],*next;k;k=next) {
            next=k->next;
            k->next=larger[k->hash&mask]; larger[k->hash&mask]=k;
        }
    free(r->contents);
    r->contents=larger; r->content_mask=mask;
    return c;
}
/* This can't fail. */
static void install_content(run *r,content *c) {
    content **chain=r->contents+(c->hash&r->content_mask);
    c->next=*chain; *chain=c;
    ++r->content_count;
}
#endif
#endif
#ifndef LOOM_A2
static m1_status seed(run *r) {
    const m1_offer *o=r->o;
    if (o->pool_count>PTRDIFF_MAX/sizeof(block *)) return M1_INCOMPLETE;
    r->pool=calloc(o->pool_count?o->pool_count:1,sizeof(block *));
    if (!r->pool) return M1_INCOMPLETE;
    const char *input=NULL;
    for (size_t i=0;i<o->admission_count;++i)
        if (!strcmp(o->admissions[i].handle,o->offered)) input=o->admissions[i].reference;
    for (size_t i=0;i<o->pool_count;++i) {
        const char *id=o->pool[i].key;
        m1_nat value={0};
        m1_num parsed=m1_nat_parse(&value,o->pool[i].decimal);
        if (parsed!=NAT_OK) return parsed==NAT_INVALID?M1_INVALID:M1_INCOMPLETE;
        bool admitted=input && !strcmp(id,input);
        bool root=admitted;
        for (size_t j=1;j<r->im->count;++j) {
            const node *p=&r->im->nodes[j];
            if (p->op==LITERAL && !strcmp(p->literal,id)) root=true;
        }
        if (lookup(r,&value)) { m1_nat_clear(&value); return M1_INVALID; }
        key *k=make_key(&value,(name){id,0});
        if (!k) { m1_nat_clear(&value); return M1_INCOMPLETE; }
        k->next=r->names; r->names=k;
        if (!root) { m1_nat_clear(&value); continue; }
        block *b=allocate_block(0);
        if (!b) { m1_nat_clear(&value); return M1_INCOMPLETE; }
        b->n=value; b->id=k->id; b->state=LIVE; b->pool=true; b->refs=1;
        r->pool[i]=b; live_pool_acquire();
        if (m1_nat_width(&value,&b->width)!=NAT_OK) return M1_INCOMPLETE;
        if (admitted) r->input=b;
    }
    if (input && !r->input) return M1_INVALID;
    /* A literal without an entry is a fault of the document, also in a definition that nothing calls. No event may be printed before it. */
    for (size_t j=1;j<r->im->count;++j) {
        const node *p=&r->im->nodes[j];
        if (p->op!=LITERAL) continue;
        size_t i=0;
        while (i<o->pool_count && strcmp(p->literal,o->pool[i].key)) ++i;
        if (i==o->pool_count) return M1_INVALID;
    }
    /* So is a handle without one, also a handle that is not offered. */
    for (size_t j=0;j<o->admission_count;++j) {
        bool found=false;
        for (size_t i=0;i<o->pool_count && !found;++i) found=!strcmp(o->admissions[j].reference,o->pool[i].key);
        if (!found) return M1_INVALID;
    }
    return M1_OK;
}
#else
/* The catalogue of an E2 offer. The checks look each label up, a slot's label
   again after its child is finished. After them an entry is a number, and a
   tuple's slots are numbers of entries. */
typedef struct { const char **text; size_t *at,mask; } text_index; /* at: a number plus one, or 0 */
typedef enum { NEW,OPEN,CHECKED,MADE } progress;
typedef struct {
    text_index keys,handles;
    size_t *contents;     /* a table as in text_index, by content */
    size_t *entry;        /* for each slot of the offer, the entry it names */
    size_t *next,*above;  /* for each entry, its next slot, and the entry above it plus one */
    progress *state;
    size_t *literal;      /* for each written literal, its entry */
    size_t offered;
    block **made;
#ifdef LOOM_A3
    size_t count;         /* of the values */
    m1_nat *value;        /* of a natural, however it is spelled */
    size_t *reserved;     /* for each reserved label, its entry */
    size_t *counted,*entered; /* for each entry that a reserved walk has left, its grounds plus one, and the count before it */
#endif
} catalogue;
static bool open_index(text_index *x,size_t count,size_t size) {
    x->text=calloc(count+1,sizeof *x->text);
    x->at=calloc(size,sizeof *x->at);
    x->mask=size-1;
    return x->text && x->at;
}
/* Number i gets this text, unless an earlier number has it. */
static bool enter_text(text_index *x,size_t i,const char *text) {
    size_t at=text_hash(text)&x->mask;
    for (;x->at[at];at=(at+1)&x->mask)
        if (!strcmp(x->text[x->at[at]-1],text)) return false;
    x->text[i]=text; x->at[at]=i+1;
    return true;
}
static bool find_text(const text_index *x,const char *text,size_t *i) {
    for (size_t at=text_hash(text)&x->mask;x->at[at];at=(at+1)&x->mask)
        if (!strcmp(x->text[x->at[at]-1],text)) { *i=x->at[at]-1; return true; }
    return false;
}
#ifdef LOOM_A3
static bool is_natural(const m1_natural_entry *e) { return e->decimal || e->bits; }
#else
#define is_natural(e) ((e)->decimal)
#endif
static size_t content_hash(const run *r,const catalogue *c,size_t i) {
    const m1_natural_entry *e=r->o->pool+i;
#ifndef LOOM_A3
    if (e->decimal) return text_hash(e->decimal);
#endif
    size_t h=e->arity;
#ifdef LOOM_A3
    for (size_t j=0;j<c->value[i].count;++j) h=mixed(h,c->value[i].limbs[j]);
    if (e->choice) h=mixed(mixed(mixed(h,text_hash(e->choice)),text_hash(e->count)),text_hash(e->number));
#endif
    for (size_t j=0;j<e->arity;++j) h=mixed(h,c->entry[e->first+j]);
    return h^(h>>32);
}
/* All earlier contents differ, so equal children are the same entry. */
static bool same_content(const run *r,const catalogue *c,size_t i,size_t k) {
    const m1_natural_entry *a=r->o->pool+i,*b=r->o->pool+k;
#ifdef LOOM_A3
    /* One natural in two spellings is one value. A case is its written descriptor, whatever the program declares. */
    if (is_natural(a) || is_natural(b)) return is_natural(a) && is_natural(b) && m1_nat_equal(c->value+i,c->value+k);
    if (!a->choice!=!b->choice || (a->choice && (strcmp(a->choice,b->choice) || strcmp(a->count,b->count) || strcmp(a->number,b->number)))) return false;
#else
    if (a->decimal || b->decimal) return a->decimal && b->decimal && !strcmp(a->decimal,b->decimal);
#endif
    if (a->arity!=b->arity) return false;
    for (size_t j=0;j<a->arity;++j)
        if (c->entry[a->first+j]!=c->entry[b->first+j]) return false;
    return true;
}
static bool enter_content(run *r,catalogue *c,size_t i) {
    size_t at=content_hash(r,c,i)&c->keys.mask;
    for (;c->contents[at];at=(at+1)&c->keys.mask)
        if (same_content(r,c,i,c->contents[at]-1)) return fail(r,"catalogue: two entries hold one value");
    c->contents[at]=i+1;
    return true;
}
#ifdef LOOM_A3
static bool read_natural(m1_nat *n,const m1_natural_entry *e) {
    if (!e->bits) return m1_nat_parse(n,e->decimal)==NAT_OK;
    size_t width=strlen(e->bits);
    if (!a1_reserve(n,width)) return false;
    for (size_t j=0;j<width;++j) if (e->bits[j]=='1') n->limbs[j/32]|=UINT32_C(1)<<(j%32);
    return true;
}
static bool read_values(run *r,catalogue *c) {
    for (size_t i=0;i<r->o->pool_count;++i) {
        const m1_natural_entry *e=r->o->pool+i;
        m1_nat *n=c->value+i;
        if (!is_natural(e)) continue;
        if (!read_natural(n,e)) { r->resource="memory guard"; return false; }
        r->zero|=m1_nat_zero(n);
    }
    return true;
}
static name natural_name(const char *label,const m1_nat *n) {
    static const char natural_zero[]="natural-zero";
    return m1_nat_zero(n)?(name){natural_zero,A1_CANONICAL}:(name){label,0};
}
static int by_length(const char *a,const char *b) { /* two decimal texts without leading zeros */
    size_t m=strlen(a),n=strlen(b);
    return m!=n?(m>n?1:-1):strcmp(a,b);
}
/* What a name of the pool denotes in this program: a number, or SPOILED with no single count, or UNDECLARED. */
#define SPOILED (SIZE_MAX-1)
#define UNDECLARED SIZE_MAX
static size_t choice_number(const image *im,const char *text) {
    for (size_t low=0,high=im->spoiled_count;low<high;) {
        size_t i=low+(high-low)/2;
        int d=strcmp(text,im->spoiled[i]);
        if (!d) return SPOILED;
        if (d<0) high=i; else low=i+1;
    }
    for (size_t i=0;i<A1_BUILT_IN;++i) if (!strcmp(text,im->choices[i].name)) return i;
    for (size_t low=A1_BUILT_IN,high=im->choice_count;low<high;) {
        size_t i=low+(high-low)/2;
        int d=strcmp(text,im->choices[i].name);
        if (!d) return i;
        if (d<0) high=i; else low=i+1;
    }
    return UNDECLARED;
}
/* One limit for the entries that the offered and the literal roots reach together, counted on every path, one for the labels that
   the reserved roots reach, each counted once, and one for the grounds below the reserved roots, on every path (S3 A04). */
#define A1_WALK 100000
static bool excess(run *r) { return fail(r,"the walk of the admitted roots reached its bound of 100000 entries"); }
/* One ground at the entry on top of the path. */
static bool note(run *r,const catalogue *c,size_t i,int kind,size_t site,const char *cause) {
    if (r->root_faults++) return true;
    size_t depth=0;
    for (size_t at=i+1;at;at=c->above[at-1]) ++depth;
    r->found.path=malloc(depth*sizeof *r->found.path);
    if (!r->found.path) { r->resource="memory guard"; return false; }
    r->found.cause=cause; r->found.kind=kind; r->found.site=site; r->found.depth=depth;
    for (size_t at=i+1;at;at=c->above[at-1]) r->found.path[--depth]=at-1;
    return true;
}
/* Every case that the root reaches is checked against the program's declaration and, apart from it, its number against its own
   count (E3-d). A label that a reserved root has reached before gives its grounds again without another walk. Another root walks
   it again. The path lies in the arrays, as in descend, and no entry is twice on one path. */
static bool walk_root(run *r,catalogue *c,size_t root,int kind,size_t site,size_t *steps,size_t *grounds) {
    size_t top=0,i=root;
    for (;;) {
        const m1_natural_entry *e=r->o->pool+i;
        if (kind==RESERVED_ROOT && c->counted[i]) {
            *grounds+=c->counted[i]-1; r->root_faults+=c->counted[i]-1;
        } else {
            if (++*steps>A1_WALK) return excess(r);
            size_t before=*grounds;
            c->next[i]=0; c->above[i]=top; top=i+1;
            if (kind==RESERVED_ROOT) c->entered[i]=before;
            if (e->choice) {
                size_t k=choice_number(r->im,e->choice);
                if (k==UNDECLARED || (k!=SPOILED && strcmp(e->count,r->im->choices[k].count))) {
                    ++*grounds;
                    if (!note(r,c,i,kind,site,"choice-descriptor-outside-program")) return false;
                }
                if (by_length(e->number,e->count)>=0) {
                    ++*grounds;
                    if (!note(r,c,i,kind,site,"root-case-number-out-of-range")) return false;
                }
            }
        }
        if (kind==RESERVED_ROOT && *grounds>A1_WALK) return excess(r);
        while (top && c->next[top-1]==r->o->pool[top-1].arity) {
            i=top-1; top=c->above[i];
            if (kind==RESERVED_ROOT) c->counted[i]=*grounds-c->entered[i]+1;
        }
        if (!top) return true;
        e=r->o->pool+top-1;
        i=c->entry[e->first+c->next[top-1]++];
    }
}
static bool check_roots(run *r,catalogue *c) {
    size_t steps=0,grounds=0;
    if (!r->unmapped && !walk_root(r,c,c->offered,INPUT_ROOT,0,&steps,&grounds)) return false;
    for (size_t i=0;i<r->im->written_count;++i)
        if (!walk_root(r,c,c->literal[i],LITERAL_ROOT,r->im->written[i],&steps,&grounds)) return false;
    steps=grounds=0;
    for (size_t i=0;i<r->o->builtin_count;++i)
        if (!walk_root(r,c,c->reserved[i],RESERVED_ROOT,0,&steps,&grounds)) return false;
    return true;
}
#endif
/* Fill a private block with borrowed children, then publish it in one step that
   cannot fail. The offer has fewer slots and entries than 2^32, so no count
   overflows. The entry has one holder, the pool, and each slot is one more. */
static bool make_block(run *r,catalogue *c,size_t i) {
    const m1_natural_entry *e=r->o->pool+i;
    block *b=allocate_block(e->arity);
    if (!b) { r->resource="memory guard"; return false; }
#ifdef LOOM_A3
    b->kind=is_natural(e)?A1_NATURAL:e->choice?A1_CASE:A1_TUPLE; b->width=1;
    if (e->choice) {
        b->tag=(struct case_tag){choice_number(r->im,e->choice),clamped(e->number)}; /* no ground is left, so the choice is declared */
        if (by_length(e->number,"18446744073709551615")>0) { discard(r,b); r->resource="a case number beyond a machine word"; return false; }
    }
    if (is_natural(e) && (m1_nat_copy(&b->n,c->value+i)!=NAT_OK || m1_nat_width(&b->n,&b->width)!=NAT_OK)) {
#else
    b->kind=e->decimal?A1_NATURAL:A1_TUPLE; b->width=1;
    if (e->decimal && (m1_nat_parse(&b->n,e->decimal)!=NAT_OK || m1_nat_width(&b->n,&b->width)!=NAT_OK)) {
#endif
        discard(r,b); r->resource="memory guard";
        return false;
    }
    for (size_t j=0;j<e->arity;++j) {
        block *child=c->made[c->entry[e->first+j]];
        if (!child || !live(child)) { fail_holder(r,child,"pool slot","install"); discard(r,b); return false; }
        b->slot[j]=child;
    }
#ifdef LOOM_A3
    b->id=is_natural(e)?natural_name(e->key,&b->n):(name){e->key,0};
#else
    b->id=(name){e->key,0};
    if (b->kind==A1_TUPLE) {
        content *k=reserve_content(r,b,slots_hash(b));
        if (!k) { discard(r,b); r->resource="memory guard"; return false; }
        k->id=b->id;
        install_content(r,k);
    }
#endif
    b->pool=true; b->state=LIVE; b->refs=1; live_pool_acquire();
    for (size_t j=0;j<e->arity;++j) { ++b->slot[j]->refs; live_pool_acquire(); }
    c->made[i]=b; r->pool[r->registered++]=b;
    return true;
}
/* Finish this entry after the entries in its slots, from left to right. The
   path lies in the arrays, so neither depth nor width uses the C stack, and no
   list of waiting siblings grows. To finish is to check, or later to make. */
static bool descend(run *r,catalogue *c,size_t root,progress done) {
    const m1_offer *o=r->o;
    if (c->state[root]==done) return true;
    size_t top=root+1;
    c->next[root]=c->above[root]=0; c->state[root]=OPEN;
    while (top) {
        size_t i=top-1;
        const m1_natural_entry *e=o->pool+i;
        if (c->next[i]==e->arity) {
            if (!(done==MADE?make_block(r,c,i):enter_content(r,c,i))) return false;
            c->state[i]=done; top=c->above[i];
            continue;
        }
        size_t slot=e->first+c->next[i];
        if (done==CHECKED && !find_text(&c->keys,o->slots[slot],c->entry+slot)) return fail(r,"catalogue: a slot names no entry");
        size_t child=c->entry[slot];
        if (c->state[child]==OPEN) return fail(r,"catalogue: an entry contains itself");
        if (c->state[child]==done) { ++c->next[i]; continue; }
        c->next[child]=0; c->above[child]=top; c->state[child]=OPEN;
        top=child+1;
    }
    return true;
}
static void free_catalogue(catalogue *c) {
#ifdef LOOM_A3
    for (size_t i=0;i<c->count;++i) m1_nat_clear(c->value+i);
    free(c->value); free(c->reserved); free(c->counted); free(c->entered);
#endif
    free(c->keys.text); free(c->keys.at); free(c->handles.text); free(c->handles.at);
    free(c->contents); free(c->entry); free(c->next); free(c->above); free(c->state); free(c->literal); free(c->made);
}
static size_t table_size(size_t count) {
    size_t size=16;
    while (size<2*count) size*=2;
    return size;
}
/* Every entry, used or not, then the mapping and the literals. No name is
   seeded and no block is made here. The counts come from an offer of at most
   8,000,000 bytes, so the sums and products fit. */
static bool check_catalogue(run *r,catalogue *c) {
    const m1_offer *o=r->o;
    size_t n=o->pool_count,size=table_size(n);
    c->contents=calloc(size,sizeof *c->contents);
    c->entry=calloc(o->slot_count+1,sizeof *c->entry);
    c->next=calloc(n+1,sizeof *c->next);
    c->above=calloc(n+1,sizeof *c->above);
    c->state=calloc(n+1,sizeof *c->state);
    c->literal=calloc(r->im->written_count+1,sizeof *c->literal);
    c->made=calloc(n+1,sizeof(block *));
#ifdef LOOM_A4
    r->pool=calloc(n+3,sizeof(block *)); /* with the two constants and the standing zero */
#else
    r->pool=calloc(n+2,sizeof(block *)); /* with the two constants */
#endif
    r->literals=calloc(r->im->count,sizeof(block *));
#ifndef LOOM_A3
    r->contents=calloc(size,sizeof *r->contents);
    r->content_mask=size-1;
#endif
    if (!open_index(&c->keys,n,size) || !open_index(&c->handles,o->admission_count,table_size(o->admission_count)) ||
        !c->contents || !c->entry || !c->next || !c->above || !c->state || !c->literal || !c->made ||
#ifdef LOOM_A3
        !r->pool || !r->literals) { r->resource="memory guard"; return false; }
#else
        !r->pool || !r->literals || !r->contents) { r->resource="memory guard"; return false; }
#endif
#ifdef LOOM_A3
    c->value=calloc(n+1,sizeof *c->value);
    c->reserved=calloc(o->builtin_count+1,sizeof *c->reserved);
    c->counted=calloc(n+1,sizeof *c->counted);
    c->entered=calloc(n+1,sizeof *c->entered);
    if (!c->value || !c->reserved || !c->counted || !c->entered) { r->resource="memory guard"; return false; }
    c->count=n;
    if (!read_values(r,c)) return false;
#endif
    for (size_t i=0;i<n;++i)
        if (!enter_text(&c->keys,i,o->pool[i].key)) return fail(r,"catalogue: a label occurs twice");
    for (size_t i=0;i<o->admission_count;++i)
        if (!enter_text(&c->handles,i,o->admissions[i].handle)) return fail(r,"catalogue: a handle occurs twice");
    for (size_t i=0;i<n;++i) if (!descend(r,c,i,CHECKED)) return false;
    size_t target=0;
    for (size_t i=0;i<o->admission_count;++i)
        if (!find_text(&c->keys,o->admissions[i].reference,&target)) return fail(r,"catalogue: a handle names no entry");
    r->unmapped=!find_text(&c->handles,o->offered,&target);
    if (!r->unmapped) (void)find_text(&c->keys,o->admissions[target].reference,&c->offered);
    for (size_t i=0;i<r->im->written_count;++i)
        if (!find_text(&c->keys,r->im->nodes[r->im->written[i]].literal,c->literal+i)) return fail(r,"catalogue: a literal names no entry");
#ifdef LOOM_A3
    for (size_t i=0;i<o->builtin_count;++i)
        if (!find_text(&c->keys,o->builtin[i],c->reserved+i)) return fail(r,"catalogue: a reserved label names no entry");
#endif
    return true;
}
#ifdef LOOM_A3
static bool name_numerals(run *r) { (void)r; return true; } /* no name is looked up, so a numeral that no root reaches needs none */
#else
/* Each numeral of the offer has its pool name before entry, also one that no
   root reaches (P2 section 4). Such a one gets no block. */
static bool name_numerals(run *r) {
    for (size_t i=0;i<r->o->pool_count;++i) {
        const m1_natural_entry *e=r->o->pool+i;
        if (!is_natural(e)) continue;
        m1_nat value={0};
        key *k=m1_nat_parse(&value,e->decimal)==NAT_OK?make_key(&value,(name){e->key,0}):NULL;
        m1_nat_clear(&value);
        if (!k) { r->resource="memory guard"; return false; }
        k->next=r->names; r->names=k;
    }
    return true;
}
#endif
/* A private constant with its slot filled gets the pool as its one holder. */
#ifdef LOOM_A3
static bool hold_constant(run *r,block *b,const char *word) {
    b->width=1; b->id=(name){word,A1_BUILTIN};
    b->state=LIVE; b->pool=true; b->refs=1; live_pool_acquire();
    if (b->arity) { ++b->slot[0]->refs; live_pool_acquire(); }
    r->pool[r->registered++]=b;
    return true;
}
#else
/* In E2 it enters the index first. Without storage for that it is freed. */
static bool hold_constant(run *r,block *b,const char *word) {
    b->width=1; b->id=(name){word,A1_BUILTIN};
    content *k=reserve_content(r,b,slots_hash(b));
    if (!k) { discard(r,b); r->resource="memory guard"; return false; }
    k->id=b->id;
    install_content(r,k);
    b->state=LIVE; b->pool=true; b->refs=1; live_pool_acquire();
    if (b->arity) { ++b->slot[0]->refs; live_pool_acquire(); }
    r->pool[r->registered++]=b;
    return true;
}
#endif
/* The constants of a2-pair (S2 2.2) and of E3 (S3 A06), after all that the roots reach. If the pool has a block of the empty tuple, it
   is the constant, with no second holder. Else one is made. In E2 a paid formation of the empty tuple finds it; in E3 that makes a
   value of its own. None is case 0 of option and holds it. In E2 no case is in the pool, so none is always made here. In E3 it is
   looked for first, as the empty tuple is. */
static bool install_constants(run *r) {
    static const char empty_tuple[]="empty-tuple",none[]="none";
    block *e=NULL;
    for (size_t i=0;!e && i<r->registered;++i)
        if (r->pool[i]->kind==A1_TUPLE && !r->pool[i]->arity) e=r->pool[i];
    if (!e) {
        e=allocate_block(0);
        if (!e) { r->resource="memory guard"; return false; }
        e->kind=A1_TUPLE;
        if (!hold_constant(r,e,empty_tuple)) return false;
    }
#ifdef LOOM_A3
    for (size_t i=0;i<r->registered;++i) {
        block *p=r->pool[i];
        if (p->kind==A1_CASE && !p->tag.choice && !p->tag.number && p->slot[0]==e) { r->none=p; return true; }
    }
#endif
    block *b=allocate_block(1);
    if (!b) { r->resource="memory guard"; return false; }
    b->kind=A1_CASE;
    b->slot[0]=e;
    if (!hold_constant(r,b,none)) return false;
    r->none=b;
    return true;
}
#ifdef LOOM_A4
/* The standing zero of n divided by 0. If the pool has a block of the number zero, it is that block, with no second holder. Else one is made here,
   before the first event, so that no division has to find room for it. A program that doesn't divide gets none. */
static bool install_zero(run *r) {
    bool divides=false;
    for (size_t i=1;i<r->im->count && !divides;++i) divides=r->im->nodes[i].op==DIVMOD;
    if (!divides) return true;
    for (size_t j=0;j<r->registered;++j)
        if (r->pool[j]->kind==A1_NATURAL && m1_nat_zero(&r->pool[j]->n)) { r->standing=r->pool[j]; return true; }
    block *b=allocate_block(0);
    if (!b || !a1_reserve(&b->n,1)) { discard(r,b); r->resource="memory guard"; return false; }
    b->width=1; b->id=natural_name(NULL,&b->n);
    b->state=LIVE; b->pool=true; b->refs=1; live_pool_acquire();
    r->standing=r->pool[r->registered++]=b;
    return true;
}
#endif
/* The pool: the offered root, then the written literals, each after its
   children. An entry that none of them reaches gets no block. */
static bool install(run *r,catalogue *c) {
    if (!descend(r,c,c->offered,MADE)) return false;
    r->input=c->made[c->offered];
    for (size_t i=0;i<r->im->written_count;++i) {
        if (!descend(r,c,c->literal[i],MADE)) return false;
        r->literals[r->im->written[i]]=c->made[c->literal[i]];
    }
#ifdef LOOM_A3
    for (size_t i=0;i<r->o->builtin_count;++i) if (!descend(r,c,c->reserved[i],MADE)) return false;
    if (!install_constants(r)) return false;
#ifdef LOOM_A4
    if (!install_zero(r)) return false;
#endif
#else
    if (!strcmp(r->o->profile,"a2-pair") && !install_constants(r)) return false;
#endif
    return name_numerals(r);
}
#endif
/* Enter a run block once. Pool blocks answer to the pool's own count. */
static block *meet(block *b,block *top) {
    if (!live(b)) { live_inconsistent(); return top; }
    if (b->pool || b->mark) return top;
    b->mark=true; b->link=top;
    return b;
}
/* S1. Count the holders: each live ticket, each full slot that a suspended
   release left, and each slot of a run block reached from these. The stack
   lies in the links of live blocks, which no release uses. */
static void walk(run *r) {
    size_t n=0;
    block *top=NULL;
    for (size_t i=0;i<r->im->capacity;++i) {
        block *b=r->im->tickets[i].box;
        if (b) { ++n; top=meet(b,top); }
    }
    for (block *t=r->dying;t;t=t->link)
        for (size_t i=0;!t->pool && i<t->arity;++i)
            if (t->slot[i]) { ++n; top=meet(t->slot[i],top); }
    while (top) {
        block *t=top;
        top=t->link; t->link=NULL;
        for (size_t i=0;i<t->arity;++i) {
            if (!t->slot[i]) { live_inconsistent(); continue; }
            ++n; top=meet(t->slot[i],top);
        }
    }
    live_walk(n);
}
/* A holder that close finds. If its block is dead, there is nothing to release. */
static bool stale(run *r,const block *b,const char *holder) {
    if (live(b)) return false;
    if (!r->fault) fail_holder(r,b,holder,"close");
    A1_GUARD(abandoned_holder,++r->abandoned;)
    return true;
}
static void close_run(run *r) {
    walk(r);
    r->closing=true;
    /* First what a fault left on the release stack, each block from its first
       slot, so that the drain visits what the walk counted. */
    for (block *t=r->dying;t;t=t->link) {
        A1_GUARD(missing_edge,for (size_t i=t->refs;i<t->arity;++i) if (!t->slot[i]) ++r->missing_edges;)
        t->refs=0;
    }
    release_slots(r);
    for (size_t i=0;i<r->im->capacity;++i) {
        block *b=r->im->tickets[i].box;
        r->im->tickets[i].box=NULL;
        if (b && !stale(r,b,"ticket")) { live_backstop(); drop(r,b); }
    }
#ifdef LOOM_A2
    for (size_t i=r->registered;i-->0;) /* the last made goes first */
        if (!stale(r,r->pool[i],"pool")) { live_pool_close(); drop(r,r->pool[i]); }
    free(r->literals);
#ifndef LOOM_A3
    for (size_t i=0;r->contents && i<=r->content_mask;++i)
        while (r->contents[i]) { content *k=r->contents[i]; r->contents[i]=k->next; free(k); }
    free(r->contents);
#endif
#else
    if (r->pool) for (size_t i=0;i<r->o->pool_count;++i)
        if (r->pool[i] && !stale(r,r->pool[i],"pool")) { live_pool_close(); drop(r,r->pool[i]); }
#endif
#ifdef LOOM_A3
    free(r->found.path);
#endif
    free(r->fallback.data);
    free(r->pool);
#ifdef LOOM_A4
    m1_nat_clear(&r->work); m1_nat_clear(&r->construction);
#endif
#ifndef LOOM_A3
    while (r->names) { key *k=r->names; r->names=k->next; forget(k); }
#endif
    A1_GUARD(quarantine_end,while (r->quarantine) { block *b=r->quarantine; r->quarantine=b->link; free(b); })
}
static ticket *owner(run *r,activation *f,cell *c,size_t index,const char *use) {
    if (!c->box) { fail(r,a1_cell_name(f->call,index,true)); return NULL; }
    if (c->index>=r->im->capacity) { fail(r,"ticket index"); return NULL; }
    ticket *t=r->im->tickets+c->index;
    if (!t->box) { fail(r,"retired ticket"); return NULL; }
    if (t->gen!=c->gen) { fail(r,"ticket generation"); return NULL; }
    if (jumped(f) && c!=r->result && t->holder==c && t->activation!=f->number) {
        fail_numbers(r,"holder activation",cell_name(f,index),f->number,"ticket",t->activation);
        return NULL;
    }
#ifdef A1_PLANT_CP3b
    if (r->prefix!=5)
#endif
    if (t->holder!=c || t->activation!=(c==r->result?0:f->number)) { fail(r,"holder pair"); return NULL; }
    if (t->box!=c->box) { fail(r,"block comparison"); return NULL; }
    if (!live(t->box)) { fail_holder(r,t->box,cell_name(f,index),use); return NULL; }
    return t;
}
bool a1_release(run *r,activation *f,size_t i,bool cleanup) {
    cell *c=i==SIZE_MAX?r->result:f->cells+i;
#ifdef A1_PLANT_A431
    if (!cleanup && f->number==2 && i==0) {
        A1_OBS(r,A1_CONTROL,c->box && r->im->tickets[c->index].ordinal==2 && !f->cells[1].box);
        return true;
    }
#endif
#if defined(A1_PLANT_CP1) || defined(A1_PLANT_CP1_omit)
    if (cleanup && !f->caller && !i) {
        r->current=0;
        A1_OBS(r,A1_CONTROL,c->box && r->im->tickets[c->index].ordinal==1);
        return true;
    }
#endif
#ifdef A1_PLANT_CB3x
    if (cleanup && i==2) {
        ticket *saved=r->im->tickets+c->index;
        r->current=saved->site;
        A1_OBS(r,A1_CONTROL,c->box && saved->holder==c && saved->ordinal==3 && !f->cells[3].box);
        return true;
    }
#endif
#ifdef A1_PLANT_CL1s
    if (cleanup && !f->caller && !i) {
        const ticket *t=r->im->tickets+c->index;
        A1_OBS(r,A1_CONTROL,c->box && t->holder==c && t->ordinal==1 && t->activation==1 && r->stop==HOST);
        return true;
    }
#endif
#ifdef A1_PLANT_DC6x
    /* The entry never returns, so this normal release is the jump's. */
    if (!cleanup && !i) {
        const ticket *t=r->im->tickets+c->index;
        A1_OBS(r,A1_CONTROL,c->box && t->holder==c && t->activation==f->number && f->number+1==r->activation);
        return true;
    }
#endif
#ifdef A1_PLANT_TJ1
    if (!cleanup && i==2 && f->number==1) {
        const ticket *t=r->im->tickets+c->index;
        A1_OBS(r,A1_CONTROL,c->box && t->holder==c && t->ordinal==3 && t->activation==1);
        return true;
    }
#endif
#ifdef A1_O9_LIVE
    if (cleanup) {
        if (!r->observation) {
            size_t live=0;
            for (size_t j=0;j<r->im->capacity;++j) if (r->im->tickets[j].box) ++live;
            A1_OBS(r,A1_CONTROL,live==A1_O9_LIVE && f->number==64 && f->level==64);
        }
        return true;
    }
#endif
    if (!c->box) return cleanup || fail(r,a1_cell_name(f->call,i,false));
    ticket *t=owner(r,f,c,i,"release");
    if (!t) return false;
    block *b=t->box;
#ifdef A1_PLANT_IX0C
    if (b->refs==1 && b->id.formed==1) {
        key **p=&r->names;
        while (*p && (*p)->id.formed!=1) p=&(*p)->next;
        if (*p) { key *dead=*p; *p=dead->next; forget(dead); A1_OBS(r,"forget-first",!lookup(r,&b->n)); }
    }
#endif
#ifdef LOOM_A3
    if (c->index<r->low) r->low=c->index;
#endif
    *c=(cell){0};
    *t=(ticket){.gen=t->gen+1u};
    live_release();
    return drop(r,b);
}
bool a1_move(run *r,activation *f,size_t i) {
    cell *src=f->cells+i;
    ticket *t=owner(r,f,src,i,"move");
    if (!t) return false;
    A1_GUARD(move_empty,if (r->result->box) return fail(r,"full projection destination");)
    *r->result=*src; t->holder=r->result; t->activation=0;
    *src=(cell){0};
    return true;
}
/* A pending set owns producers only. Cells remain the sole ticket handles. */
static argument_set *find_set(run *r,activation *f,size_t site) {
    for (size_t n=r->depth;n;--n) {
        argument_set *a=&r->im->sets[n-1];
        if (a->number==f->number && a->site==site) return a;
    }
    fail(r,"argument set closed");
    return NULL;
}
bool a1_open(run *r,activation *f,size_t site) {
    const image *im=r->im;
    size_t k=im->nodes[site].arity;
    if (k>im->position_count-r->used) return fail(r,"argument set width");
    if (r->depth==im->set_count) return fail(r,"argument set table");
    argument_set *a=&im->sets[r->depth++];
    *a=(argument_set){f->number,site,r->used};
    for (size_t j=0;j<k;++j) im->positions[r->used++]=(producer){0};
    return true;
}
static void pop_set(run *r,bool cleanup) {
    (void)cleanup;
    argument_set *a=&r->im->sets[--r->depth];
    r->used=a->offset;
    *a=(argument_set){0};
}
void a1_close(run *r,activation *f) {
    /* No intervening event since this specific call passed its check. */
    (void)f;
#ifdef A1_PLANT_A432
    if (r->depth==2 && r->prefix==3) {
        argument_set *outer=r->im->sets;
        outer->number=0;
        A1_OBS(r,A1_CONTROL,!outer->number && outer[1].number==f->caller->number && outer[1].site==f->call && f->call==r->current);
        return;
    }
#endif
    pop_set(r,false);
}
void a1_abandon(run *r,activation *f) {
    while (r->depth && r->im->sets[r->depth-1].number==f->number) pop_set(r,true);
}
/* The node that has the visit counter and the literal of node i's site. */
#ifdef LOOM_A3
#define FIRST(im,i) ((im)->first?(im)->first[i]:(i))
#else
#define FIRST(im,i) (i)
#endif
#ifdef LOOM_A3
#include "a1_case.h"
#include "a1_analysis.h"
#endif
bool a1_bind(run *r,activation *f,size_t i) {
    const node *s=r->im->nodes+i;
    cell *src=f->cells+r->im->nodes[A1_LEFT(s)].dest,*dst=f->cells+s->binding;
    ticket *t=owner(r,f,src,r->im->nodes[A1_LEFT(s)].dest,"bind");
    if (!t) return false;
#ifdef LOOM_A3
    if (!extend(r,f,s,t)) return false; /* the record of the let. Until it is sent no owner moves */
#else
    A1_GUARD(binder_empty,if (dst->box) return fail(r,a1_cell_full(f->call,s->binding));)
#endif
    *dst=*src; t->holder=dst; *src=(cell){0};
    return true;
}
/* The place that this commit supplies, if the value goes on to an argument: up through the bodies of lets. In E3 also through an analysis,
   from its subject and from the path that ran. The last commit on that way counts: the path's, or else the subject's, which then stands for
   the bare none (S3 B04). */
static producer *landing(run *r,activation *f,const node *s) {
#ifdef LOOM_A3
    while (s->parent && (r->im->nodes[s->parent].op==ANALYSIS || (s->position==2 && r->im->nodes[s->parent].op==LET)))
#else
    while (s->parent && s->position==2 && r->im->nodes[s->parent].op==LET)
#endif
        s=r->im->nodes+s->parent;
    if (!s->parent || r->im->nodes[s->parent].op!=CALL) return NULL;
    argument_set *a=find_set(r,f,s->parent);
    return a?r->im->positions+a->offset+s->position-1:NULL;
}
static cell *argument(run *r,activation *f,const node *s,size_t j) {
#ifdef A1_PLANT_A429a
    j=0;
#endif
    return f->cells+r->im->nodes[s->args[j]].dest;
}
static bool argument_fault(run *r,size_t j,const char *why) {
    static char diagnostic[80]={1};
    snprintf(diagnostic,sizeof diagnostic,"argument %zu %s",j+1,why);
    return fail(r,diagnostic);
}
static bool check_call(run *r,activation *f,size_t i) {
    const node *s=r->im->nodes+i;
    argument_set *a=find_set(r,f,i);
    if (!a) return false;
    for (size_t j=0;j<s->arity;++j) {
        cell *c=argument(r,f,s,j);
        if (!c->box) return argument_fault(r,j,"empty");
        if (c->index>=r->im->capacity) return argument_fault(r,j,"index");
        ticket *t=r->im->tickets+c->index;
        if (!t->box) return argument_fault(r,j,"retired");
        if (t->gen!=c->gen) return argument_fault(r,j,"generation");
        if (t->holder!=c || t->activation!=f->number) return argument_fault(r,j,"holder pair");
        if (t->box!=c->box) return argument_fault(r,j,"block");
        if (!live(t->box)) return fail_holder(r,t->box,cell_name(f,r->im->nodes[s->args[j]].dest),"call");
        if (t->assigned) return argument_fault(r,j,"assigned");
#ifdef LOOM_A3
        if (!t->ordinal) return argument_fault(r,j,"without a payment"); /* an empty place has the same 0 */
#endif
        if (t->ordinal!=r->im->positions[a->offset+j].ordinal) return argument_fault(r,j,"producer");
    }
    for (size_t j=0;j<s->arity;++j)
        for (size_t k=0;k<j;++k)
            if (argument(r,f,s,j)->index==argument(r,f,s,k)->index)
                return fail(r,"argument distinctness");
    for (size_t j=0;j<s->arity;++j)
        r->im->tickets[argument(r,f,s,j)->index].assigned=true;
    return true;
}
bool a1_receive(run *r,activation *f,size_t j,const cell *pass) {
    cell *dest=f->cells+j;
    A1_GUARD(parameter_empty,if (dest->box) return fail(r,a1_cell_full(f->call,j));)
#ifdef LOOM_A4
    if (!j) {
        if (r->called!=f->call || (r->handed && r->handed!=f->call)) return fail(r,"a definition entered for another call");
        if (r->handed) f->origin=r->waiting;
        r->handed=0;
    }
#endif
    *dest=*pass;
    ticket *t=r->im->tickets+dest->index;
#ifdef LOOM_A3
    t->payer=t->activation;
#endif
    t->holder=dest;
    t->activation=f->number;
    return true;
}
bool a1_return(run *r,activation *f,size_t i) {
    const node *s=r->im->nodes+A1_WAITING(f);
#ifdef A1_PLANT_CP4
    cell *a=f->cells,*b=a+1;
    b->index=a->index; b->gen=a->gen;
    A1_OBS(r,A1_CONTROL,b->box && b->box==a->box && b->index==a->index && b->gen==a->gen);
#endif
    (void)landing(r,f->caller,s);
    if (r->fault) return false;
    cell *src=f->cells+i,*dst=f->caller->cells+s->dest;
    ticket *t=owner(r,f,src,i,"return");
    if (!t) return false;
    A1_GUARD(return_empty,if (dst->box) return fail(r,a1_cell_full(f->caller->call,s->dest));)
    *dst=*src;
    t->holder=dst;
    t->activation=f->caller->number;
    t->site=f->origin.site;
    t->visit=f->origin.visit;
    t->ordinal=f->origin.ordinal;
#ifdef LOOM_A3
    t->origin=(producer){0}; /* for the caller the call has paid for it, whatever gave it in here */
#endif
    *src=(cell){0};
#if defined(A1_PLANT_CA1_ticket) || defined(A1_PLANT_CA1_set)
    if (s->parent) {
        producer *p=landing(r,f->caller,s);
        if (!p) return false;
        r->current=f->call;
#ifdef A1_PLANT_CA1_ticket
        t->ordinal=2;
        A1_OBS(r,A1_CONTROL,t->ordinal==2 && p->ordinal==3 && t->holder==dst && !t->assigned);
#else
        p->ordinal=2;
        A1_OBS(r,A1_CONTROL,t->ordinal==3 && p->ordinal==2 && t->holder==dst && !t->assigned);
#endif
    }
#endif
    return true;
}
/* O8. The paid self tail call keeps the frame. Its record has been delivered,
   and the binders and the old formals are released. Move the arguments into
   the formals, close the call's own set, and adopt the new number. The origin,
   the caller, the call and the level stay, for the return of this frame. */
bool a1_jump(run *r,activation *f,size_t i) {
    const node *s=r->im->nodes+i;
#ifdef LOOM_A3
    /* Every check of every move comes before the first move, so a refusal leaves each owner in its place (S3 B10). A ticket has one holder, and
       `owner` asks that it is this cell. So two arguments never have one ticket, and the sources are still distinct. The mark and the commit tie
       each ticket to its place in this call. */
    const argument_set *a=find_set(r,f,i);
    if (!a) return false;
    for (size_t j=0;j<s->arity;++j) {
        const ticket *t=owner(r,f,argument(r,f,s,j),r->im->nodes[s->args[j]].dest,"jump");
        if (!t) return false;
        if (!t->assigned || t->ordinal!=r->im->positions[a->offset+j].ordinal) return argument_fault(r,j,"producer");
        A1_GUARD(jump_empty,if (f->cells[j].box)
            return fail_numbers(r,"jump full destination",s->formals[j],f->number,"source",t->ordinal);)
    }
#endif
    for (size_t j=0;j<s->arity;++j) {
        cell *from=argument(r,f,s,j),*to=f->cells+j;
        ticket *t=r->im->tickets+from->index;
#ifndef LOOM_A3
        /* The old formals went after the call's check. */
        if (!from->box || !live(from->box)) return fail_holder(r,from->box,cell_name(f,r->im->nodes[s->args[j]].dest),"jump");
        A1_GUARD(jump_empty,if (to->box)
            return fail_numbers(r,"jump full destination",s->formals[j],f->number,"source",t->ordinal);)
#endif
        *to=*from;
        t->holder=to;
#ifdef LOOM_A3
        t->payer=t->activation;
#endif
        t->activation=r->activation;
        *from=(cell){0};
    }
    pop_set(r,false);
    f->number=r->activation;
    f->bound=r->prefix;
    return true;
}
#ifdef LOOM_A4
/* A paid call of another definition in last place. The binders and the old formals are released, so the arguments are all that this frame still holds.
   Give them to the caller's array, from which the next definition receives them as from any call, and which outlives this frame. As at a jump,
   every check comes before the first move. The call's own set stays open until the next definition closes it, and the origin goes along, since the
   value goes to the call that this frame was to answer. */
bool a1_hand(run *r,activation *f,size_t i,cell *pass) {
    const node *s=r->im->nodes+i;
    const argument_set *own=find_set(r,f,i);
    if (!own) return false;
    if (r->handed) return fail(r,"a call handed over twice");
    for (size_t j=0;j<s->arity;++j) {
        const ticket *paid=owner(r,f,argument(r,f,s,j),r->im->nodes[s->args[j]].dest,"hand");
        if (!paid) return false;
        if (!paid->assigned || paid->ordinal!=r->im->positions[own->offset+j].ordinal) return argument_fault(r,j,"producer");
    }
    A1_GUARD(frame_empty,size_t left=0;
        for (size_t k=0;k<r->im->capacity;++k) left+=r->im->tickets[k].box && r->im->tickets[k].activation==f->number;
        if (left!=s->arity) return fail(r,"a frame handed over with a value");)
    for (size_t j=0;j<s->arity;++j) {
        cell *from=argument(r,f,s,j);
        pass[j]=*from;
        r->im->tickets[from->index].holder=pass+j;
        *from=(cell){0};
    }
    r->waiting=f->origin;
    r->handed=i;
    return true;
}
/* The arguments of the call that waits go into the driver's array, and its other places are empty. It has room for the widest call of the group:
   the check of the text counts that. As when a call is made, nobody reads the first array again, and a1_receive says who holds the value then.
   No check and no memory. */
void a1_carry(const run *r,size_t call,const cell *given,cell *pass,size_t room) {
    for (size_t j=0;j<room;++j) pass[j]=j<r->im->nodes[call].arity?given[j]:(cell){0};
}
/* A driver that has no way for this site. The program's text can't reach it. */
bool a1_lost(run *r) { return fail(r,"a call without its way"); }
#endif
#ifdef LOOM_A3
#include "a1_rules.h"
#endif
static size_t preflight(run *r,activation *f,size_t destination,size_t site,producer **position) {
    const node *s=r->im->nodes+site;
    size_t i=0;
#if defined(A1_PLANT_A433) || defined(A1_PLANT_A433p)
    i=site;
#ifdef A1_PLANT_A433p
    if (i<r->im->capacity && r->im->tickets[i].box) i=r->im->capacity;
#endif
#elif defined(A1_PLANT_A434)
    i=(size_t)r->prefix;
#else
#ifdef LOOM_A3
    i=r->low;
#endif
    while (i<r->im->capacity && r->im->tickets[i].box) ++i;
#ifdef LOOM_A3
    r->low=i;
#endif
#endif
    if (i==r->im->capacity) { fail(r,"ticket table"); return SIZE_MAX; }
    (void)f; (void)destination;
    A1_GUARD(acquisition_empty,if (f->cells[destination].box) {
        const ticket *t=r->im->tickets+f->cells[destination].index;
        if (jumped(f) && t->activation!=f->number)
            fail_numbers(r,"full destination",cell_name(f,destination),f->number,"ticket",t->activation);
        else fail(r,a1_cell_full(f->call,destination));
        return SIZE_MAX;
    })
    *position=landing(r,f,s);
    if (r->fault) return SIZE_MAX;
    if (r->prefix==A1_LIMIT) { fail(r,"commit ordinal"); return SIZE_MAX; }
    return i;
}
static void commit(run *r,activation *f,event *e,cell *dst,size_t i,key *k,line *record,producer *position) {
    if (!e->i) {
        f->number=++r->activation;
        f->origin=(producer){0,r->im->visits[0],r->prefix+1};
        f->bound=r->prefix+1;
        f->level=1;
    }
    if (r->im->nodes[e->i].op==CALL) {
        ++r->activation;
#ifdef LOOM_A3
        r->called=e->i;
#endif
    }
    ++r->prefix;
    if (position) *position=(producer){e->i,r->im->visits[e->i],r->prefix};
#ifdef A1_PLANT_A429a
    if (position) position[1]=*position;
#endif
    r->pending=*record;
    *record=(line){0};
    ++r->published;
    if (dst) {
        ticket *t=r->im->tickets+i;
#ifdef A1_PLANT_A433
        uint32_t prior=t->gen;
        bool collision=t->box && t->ordinal==3 && t->holder==f->caller->cells+r->im->nodes[t->site].dest;
#endif
#ifdef LOOM_A3
        *t=(ticket){e->box,dst,f->number,r->prefix,r->im->visits[e->i],t->gen,false,e->i,0,{0},{0},0}; /* a let sets `bound`, and the call of an argument `payer` */
#else
        *t=(ticket){e->box,dst,f->number,r->prefix,r->im->visits[e->i],t->gen,false,e->i};
#endif
        *dst=(cell){e->box,i,t->gen};
#ifdef LOOM_A3
        /* Only a block that this event formed is still private here, and an event forms one at most, but for a division, whose two parts
           are counted below. An operation that changes either must count anew. */
        if (e->box->state==PRIVATE) ++r->formed; /* this event forms a value, and that is its number */
#endif
        e->box->state=LIVE; ++e->box->refs; live_acquire();
#ifdef LOOM_A4
        for (size_t j=0;j<2;++j) if (e->part[j]) { ++r->formed; e->part[j]->state=LIVE; e->part[j]=NULL; } /* the pair owns them from here on, see below */
#endif
#ifdef A1_PLANT_A433
        if (r->prefix==7) A1_OBS(r,A1_CONTROL,collision && t->holder==dst && t->ordinal==7 && t->gen==prior);
#endif
#ifdef A1_PLANT_A429
        if (r->prefix==3) {
            cell *a=f->cells+1;
            dst->index=a->index; dst->gen=a->gen;
            A1_OBS(r,A1_CONTROL,dst->box && dst->index==a->index && dst->gen==a->gen);
        }
#endif
#if defined(A1_PLANT_CA1p_ticket) || defined(A1_PLANT_CA1p_set)
        if (position && r->prefix==4) {
#ifdef A1_PLANT_CA1p_ticket
            t->ordinal=2;
            A1_OBS(r,A1_CONTROL,t->ordinal==2 && position->ordinal==4 && t->holder==dst && !t->assigned);
#else
            position->ordinal=2;
            A1_OBS(r,A1_CONTROL,t->ordinal==4 && position->ordinal==2 && t->holder==dst && !t->assigned);
#endif
        }
#endif
    }
#ifdef LOOM_A2
#ifndef LOOM_A3
    if (e->fresh) { install_content(r,e->fresh); r->formed=e->fresh->id.formed; e->fresh=NULL; }
#endif
    if (A1_FILLED(e))
        for (size_t j=0;j<e->box->arity;++j) { ++e->box->slot[j]->refs; live_acquire(); }
#endif
#ifdef LOOM_A3
    (void)k;
#else
    if (k) { k->next=r->names; r->names=k; r->formed=k->id.formed;
#ifdef A1_PLANT_NM1X
        ++r->per_op[r->im->nodes[e->i].op==ADD];
#endif
    }
#ifdef A1_PLANT_IX0D
    if (e->hit) ++r->formed;
#endif
#endif
    r->spent.w+=e->request.w; r->spent.c+=e->request.c;
    r->latest=e->request;
    if (!strcmp(r->o->select_definition,r->im->nodes[e->i].definition) &&
        !strcmp(r->o->select_occurrence,r->im->nodes[e->i].occ) &&
        clamped(r->o->select_visit)==r->im->visits[e->i]) {
        r->sampled=true; r->sample_cost=r->latest; r->sample_spent=r->spent;
    }
}

#ifdef LOOM_A3
/* Does the schedule stop the run at this visit, and at this boundary: before-quote, hold or commit? */
static bool due(const run *r,size_t i,const char *after) {
    const m1_offer *o=r->o;
    const node *s=r->im->nodes+i;
    return !o->schedule && !strcmp(o->stop_after,after) && !strcmp(o->stop_definition,s->definition) &&
        !strcmp(o->stop_occurrence,s->occ) && clamped(o->stop_visit)==r->im->visits[i];
}
#define scheduled(r,i) due(r,i,"before-quote")
#define HOLDS(r,i) due(r,i,"hold")
/* After prepare_stop: the schedule stops this event under its full hold, so no Stage begins. */
#define STOPPED(e) ((e)->state==HOST)
#else
#define HOLDS(r,i) false
#define STOPPED(e) false
#endif
/* The line of a stop under the full hold, ready before the hold is taken. If the schedule asks for that stop, the event ends with it. */
static bool prepare_stop(run *r,activation *f,event *e) {
    r->fallback.length=0;
#ifdef A1_FAIL_KIND
    r->fallback.growth=0;
#endif
    A1_WATCH(&r->fallback,r,1);
    e->state=HOST;
#ifdef LOOM_A3
    bool here=!e->before && HOLDS(r,e->i);
    if (here) e->cause=r->o->stop_cause;
#endif
    a1_record(r,f,e,&r->fallback);
    if (r->fault) return false;
#ifdef LOOM_A2
    if (r->fallback.over) { r->resource="record bytes"; return false; }
    e->lined=!r->fallback.failed;
#endif
    if (r->fallback.failed) { r->resource="stop record storage"; return false; }
#ifdef LOOM_A3
    if (here) { r->controlled=true; return true; }
#endif
    e->state=PAID;
    return true;
}
#ifndef LOOM_A3
static bool scheduled(const run *r,size_t i) {
    const m1_offer *o=r->o;
    const node *s=r->im->nodes+i;
    return !o->schedule && !strcmp(o->stop_definition,s->definition) &&
        !strcmp(o->stop_occurrence,s->occ) && clamped(o->stop_visit)==r->im->visits[i];
}
#endif
#ifdef LOOM_A2
static size_t bits(size_t n) { size_t k=1; while (n>>=1) ++k; return k; }
/* The operands have a wrong kind (S2 O11 to O13), or an index is out of range. The headers fix the price, all of it work, and no payload
   is read here. Under the hold the event takes the block of none, which lives in the pool. So it makes nothing and reserves nothing, and
   the commit adds one owner. */
static bool retain_none(run *r,activation *f,event *e,size_t work) {
    e->route=WRONG_KIND;
    e->request=(pair_t){work,0};
    if (work>SIZE_MAX-r->spent.w) return A1_LIMITED(r,e->i,ACCOUNT,"account capacity");
    e->deficit.w=a1_short(r->o->work,r->spent.w+work);
    if (e->deficit.w) { e->state=WORK; return true; }
    if (!prepare_stop(r,f,e)) return false;
    if (STOPPED(e)) return true;
    e->box=r->none;
    return true;
}
#endif
static bool arith(run *r,activation *f,event *e,key **reservation) {
    const node *s=r->im->nodes+e->i;
#ifdef LOOM_A2
    e->route=ARITHMETIC;
#endif
    ticket *l=owner(r,f,f->cells+r->im->nodes[A1_LEFT(s)].dest,r->im->nodes[A1_LEFT(s)].dest,"read");
    if (!l) return false;
    ticket *right=owner(r,f,f->cells+r->im->nodes[A1_RIGHT(s)].dest,r->im->nodes[A1_RIGHT(s)].dest,"read");
    if (!right) return false;
    block *x=e->x=l->box,*y=e->y=right->box;
#ifdef LOOM_A2
    if (x->kind!=A1_NATURAL || y->kind!=A1_NATURAL) {
        if (!r->none) return fail(r,"a wrong kind in a profile without none");
        if (x->width>=SIZE_MAX-y->width) return A1_LIMITED(r,e->i,QUOTE,"quote capacity");
        return retain_none(r,f,e,x->width+y->width+1);
    }
#endif
    bool add=s->op==ADD;
    if (!a1_price(add,x->width,y->width,&e->q)) return A1_LIMITED(r,e->i,QUOTE,"quote capacity");
    e->request.w=e->q.w;
    if (e->q.w>SIZE_MAX-r->spent.w || e->q.hi>SIZE_MAX-r->spent.c)
        return A1_LIMITED(r,e->i,ACCOUNT,"account capacity");
    e->deficit.w=a1_short(r->o->work,r->spent.w+e->q.w);
    if (e->deficit.w) {
        e->state=WORK;
#ifdef A1_PLANT_A5
        /* Wrong precedence when both shortfalls are proved from the headers. */
        if (a1_short(r->o->construction,r->spent.c+e->q.lo)) r->construction_first=true;
#endif
        e->request.c=e->q.lo;
        e->unknown_c=e->q.lo!=e->q.hi;
        e->deficit.c=a1_short(r->o->construction,r->spent.c+e->q.lo);
        e->unknown_d=e->deficit.c!=a1_short(r->o->construction,r->spent.c+e->q.hi);

        return true;
    }
    A1_WATCH(&e->reads,r,11);
    /* The work hold is private. The settled pair changes only at commit. */
#ifdef A1_PLANT_A17_SKIP
    size_t width=e->q.lo;
    if (a1_at_least(r->o->construction,r->spent.c+1))
        width=add?nat_size_add(&x->n,&y->n,&e->q,e):nat_size_sub(&x->n,&y->n,&e->q,e);
    else { A1_OBS(r,"skip-scan",!e->reads.length); }
#else
    size_t width=add?nat_size_add(&x->n,&y->n,&e->q,e):nat_size_sub(&x->n,&y->n,&e->q,e);
#endif
#ifdef LOOM_A2
    /* Every line from here on holds the digits, so no line of this event fits. */
    if (e->reads.over) { r->resource="record bytes"; return false; }
#endif
    if (e->reads.failed) { r->resource="record storage"; return false; }
    e->request.c=width;
#ifdef A1_PLANT_A16_ROUND
    e->request.c=32*((width-1)/32+1);
#endif
#ifdef A1_PLANT_A16_COUNT
    e->request.c=(width-1)/32+1;
#endif
    e->deficit.c=a1_short(r->o->construction,r->spent.c+e->request.c);
    if (e->deficit.c) { e->state=CONSTRUCTION; return true; }
    size_t count;
    if (!a1_space(width,&count) || count>(PTRDIFF_MAX-sizeof(block)-sizeof(key))/(2*sizeof(uint32_t)))
        return A1_LIMITED(r,e->i,WIDTH,"stage size");
    /* Every operand and balance in the emergency line is now known.
       Retain its buffer until close, including on a failed growth. */
    if (!prepare_stop(r,f,e)) return false;
    if (STOPPED(e)) return true;
    /* The full hold replaces the work hold. */
#ifdef A1_PLANT_G34_after_hold
    if (scheduled(r,e->i)) { e->state=HOST; r->controlled=true; return true; }
#endif
#ifdef A1_PLANT_A13
    A1_OBS(r,"allocate",!e->box);
    r->planted_guard=true;
    e->state=HOST; return true;
#endif
#ifdef A1_PLANT_PH1
    if (r->prefix==6) {
        for (size_t i=0;i<r->im->capacity;++i) {
            block *prior=r->im->tickets[i].box;
            if (prior && prior->id.formed==1) { e->box=prior; e->hit=true; A1_OBS(r,"reuse-first",e->box==prior && prior->refs); return true; }
        }
    }
#endif
    block *b=e->box=allocate_block(0);
    if (!b || !a1_reserve(&b->n,width)) { e->state=HOST; return true; }
    if (!(add?nat_add(&b->n,&x->n,&y->n):nat_sub_floor(&b->n,&x->n,&y->n)) ||
        m1_nat_width(&b->n,&b->width)!=NAT_OK) return fail(r,"digit fill");
#ifdef LOOM_A3
    (void)reservation;
    b->id=(name){NULL,r->formed+1};
#else
    key *found=lookup(r,&b->n);
#ifdef A1_PLANT_IX0AX
    found=NULL;
#endif
    if (found) { e->hit=true; b->id=found->id; }
    else {
#ifdef A1_PLANT_IN1
        A1_OBS(r,"reserve",b && !b->refs && !*reservation);
        r->planted_guard=true;
        e->state=HOST; return true;
#endif
        *reservation=make_key(&b->n,(name){0});
        if (!*reservation) { e->state=HOST; return true; }
        if (r->formed==A1_LIMIT) return fail(r,"formed");
        b->id.formed=r->formed+1;
#ifdef A1_PLANT_NM1X
        b->id.formed=r->per_op[add]+1;
#endif
        (*reservation)->id=b->id;
    }
#endif
#ifdef A1_PLANT_A14
    if (e->state==PAID) e->state=AFTER;
#endif
    return true;
}
#ifdef LOOM_A2
#ifdef LOOM_A3
/* The name of a value that this event forms: it is the next one formed. No table has it, so nothing is left of it when the block dies.
   A commit forms three values at most, so the number stays below 2^64 and needs no limit of its own. */
static bool name_content(run *r,event *e,block *b) { (void)e; b->id=(name){NULL,r->formed+1}; return true; }
#else
/* Under the hold: the name of the content of this block. A content that has one keeps it, else the next number is reserved. */
static bool name_content(run *r,event *e,block *b) {
    size_t hash=slots_hash(b);
    const content *found=find_content(r,b,hash);
    if (found) { e->hit=true; b->id=found->id; return true; }
    e->fresh=reserve_content(r,b,hash);
    if (!e->fresh) { e->state=HOST; return true; }
    if (r->formed==A1_LIMIT) return fail(r,"formed");
    e->fresh->id=b->id=(name){NULL,r->formed+1};
    return true;
}
#endif
/* O10, S2 4.2, and in E3 also a case (S3 A06), which is priced as a tuple of one slot.
   The fields are paid and lie in their cells. Quote and check both parts of the price, work first. Write the line of a
   possible stop. Then, under the whole hold, make the block with borrowed fields and name it (in E2, look its content up first, and
   reserve what is new).
   Nothing is published here, and a stop drops the block without touching a field. */
static bool form(run *r,activation *f,event *e) {
    const node *s=r->im->nodes+e->i;
    size_t n=s->arity,sum=0;
    e->route=FORMING;
    for (size_t j=0;j<n;++j) {
        size_t at=r->im->nodes[s->args[j]].dest;
        const ticket *t=owner(r,f,f->cells+at,at,"read");
        if (!t) return false;
        if (t->box->width>SIZE_MAX-sum) return A1_LIMITED(r,e->i,QUOTE,"quote capacity");
        sum+=t->box->width;
    }
    if (n==SIZE_MAX || sum>SIZE_MAX-n-1) return A1_LIMITED(r,e->i,QUOTE,"quote capacity");
    e->request=(pair_t){sum+n+1,n+1};
    if (e->request.w>SIZE_MAX-r->spent.w || e->request.c>SIZE_MAX-r->spent.c) return A1_LIMITED(r,e->i,ACCOUNT,"account capacity");
    e->deficit=(pair_t){a1_short(r->o->work,r->spent.w+e->request.w),a1_short(r->o->construction,r->spent.c+e->request.c)};
    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }
    if (!prepare_stop(r,f,e)) return false;
    if (STOPPED(e)) return true;
    block *b=e->box=allocate_block(n);
    if (!b) { e->state=HOST; return true; }
    b->kind=A1_TUPLE; b->width=1;
#ifdef LOOM_A3
    if (s->op==CASE) { b->kind=A1_CASE; b->tag=(struct case_tag){s->choice,s->alternative}; }
#endif
    for (size_t j=0;j<n;++j) b->slot[j]=f->cells[r->im->nodes[s->args[j]].dest].box;
    return name_content(r,e,b);
}
/* O11, S2 4.3. The price needs the headers of both operands, and all of it is work. The line of a possible stop comes before the hold, so it
   says nothing about the position. Under the hold: the index becomes a machine number only if it is no wider than the arity. An empty tuple
   settles the answer without it. One slot is read once, and its address is kept. That block has its owners, so nothing is made here, and a
   stop leaves it alone. The commit adds the new owner, before the generated code releases the index and then the tuple. */
static bool choose(run *r,activation *f,event *e) {
    const node *s=r->im->nodes+e->i;
    size_t at=r->im->nodes[s->args[0]].dest;
    const ticket *t=owner(r,f,f->cells+at,at,"read");
    if (!t) return false;
    at=r->im->nodes[s->args[1]].dest;
    const ticket *u=owner(r,f,f->cells+at,at,"read");
    if (!u) return false;
    const block *x=e->x=t->box,*y=e->y=u->box;
    if (!r->none) return fail(r,"a selection in a profile without none");
    if (x->width>=SIZE_MAX-y->width) return A1_LIMITED(r,e->i,QUOTE,"quote capacity");
    size_t work=x->width+y->width+1;
    if (x->kind!=A1_TUPLE || y->kind!=A1_NATURAL) return retain_none(r,f,e,work);
    if (!retain_none(r,f,e,work)) return false;
    e->route=OUT_OF_RANGE;
    if (e->state==WORK || STOPPED(e)) return true;
    e->read=x->arity && y->width<=bits(x->arity);
    if (!e->read) return true;
    for (size_t i=y->n.count;i--;) e->index=e->index<<32|y->n.limbs[i];
    if (e->index>=x->arity) return true;
    e->route=IN_RANGE;
    e->box=x->slot[e->index];
    return true;
}
/* O12, S2 4.3. The arity stands in the header, so the whole price is known at the quote, and there is no size pass. The natural is
   named as a sum is: in E3 it gets the next number, before E3 a content that has a name keeps it. The block is new either way. */
static bool measure(run *r,activation *f,event *e,key **reservation) {
    const node *s=r->im->nodes+e->i;
    size_t at=r->im->nodes[s->args[0]].dest;
    const ticket *t=owner(r,f,f->cells+at,at,"read");
    if (!t) return false;
    const block *x=e->x=t->box;
    if (!r->none) return fail(r,"a length in a profile without none");
    if (x->width==SIZE_MAX) return A1_LIMITED(r,e->i,QUOTE,"quote capacity");
    if (x->kind!=A1_TUPLE) return retain_none(r,f,e,x->width+1);
    size_t width=bits(x->arity);
    e->route=MEASURED;
    e->request=(pair_t){width+1,width};
    if (e->request.w>SIZE_MAX-r->spent.w || e->request.c>SIZE_MAX-r->spent.c) return A1_LIMITED(r,e->i,ACCOUNT,"account capacity");
    e->deficit=(pair_t){a1_short(r->o->work,r->spent.w+e->request.w),a1_short(r->o->construction,r->spent.c+e->request.c)};
    if (e->deficit.w || e->deficit.c) { e->state=e->deficit.w?WORK:CONSTRUCTION; return true; }
    if (!prepare_stop(r,f,e)) return false;
    if (STOPPED(e)) return true;
    block *b=e->box=allocate_block(0);
    if (!b || !a1_reserve(&b->n,width)) { e->state=HOST; return true; }
    b->width=width;
    for (size_t i=0;i<b->n.count;++i) b->n.limbs[i]=(uint32_t)(x->arity>>(32*i));
#ifdef LOOM_A3
    (void)reservation;
    b->id=(name){NULL,r->formed+1};
    return true;
#else
    const key *found=lookup(r,&b->n);
    if (found) { e->hit=true; b->id=found->id; return true; }
    key *k=*reservation=make_key(&b->n,(name){0});
    if (!k) { e->state=HOST; return true; }
    if (r->formed==A1_LIMIT) return fail(r,"formed");
    b->id.formed=r->formed+1;
    k->id=b->id;
    return true;
#endif
}
#ifdef LOOM_A4
/* What a division has made and nobody owns yet. */
static void discard_parts(run *r,event *e) {
    for (size_t j=0;j<2;++j) { discard(r,e->part[j]); e->part[j]=NULL; }
}
#define OWN_PART(j) (e->part[0] && e->part[j]==b->slot[j]) /* fresh and private: the commit is its first owner */
/* Before the commit: each field is live, or a part that this division has just made, and its count has room for every slot of this tuple. */
static bool fields_ready(run *r,const event *e,const block *b) {
    for (size_t j=0;j<b->arity;++j) {
        if (e->divided && OWN_PART(j)) continue;
#else
/* Before the commit: each field is live, and its count has room for every slot of this tuple, so equal fields need no counting. */
static bool fields_ready(run *r,const block *b) {
    for (size_t j=0;j<b->arity;++j) {
#endif
        if (!live(b->slot[j])) return a1_live_slot(r,b,j,"retain");
        if (b->slot[j]->refs>SIZE_MAX-b->arity) return fail(r,"retain overflow");
    }
    return true;
}
#include "a1_order.h"
#ifdef LOOM_A4
#include "a4_event.h"
#endif
/* An operation on paid operands: quote, checks, the line of a possible stop, hold and Stage. Each has its own function. */
static bool attempt(run *r,activation *f,event *e,key **reservation) {
    operation op=r->im->nodes[e->i].op;
    if (A1_SLOTTED(op)) return form(r,f,e);
    if (op==GET) return choose(r,f,e);
    if (op==LENGTH) return measure(r,f,e,reservation);
    if (op==COMPARE) return compare(r,f,e);
#ifdef LOOM_A4
    if (A4_ROW(op)) return reckon(r,f,e);
#endif
    return arith(r,f,e,reservation);
}
#endif
#ifdef LOOM_NOTE
#include "a1_note.h"
#endif
static bool event_step(run *r,activation *f,size_t i,bool tail) {
    const node *s=r->im->nodes+i;
#ifdef LOOM_A3
    if (s->op>CASE) return fail(r,"the operation is not in this image");
#elif defined LOOM_A2
    if (s->op>LENGTH) return fail(r,"the operation is not in this image");
#endif
#ifdef A1_PLANT_A430
    if (r->prefix==5 && s->binder_site) {
        r->current=i;
        if (!a1_release(r,f,s->binding,false)) return false;
        A1_OBS(r,A1_CONTROL,!f->cells[s->binding].box);
    }
#endif
    uint64_t *v=r->im->visits+FIRST(r->im,i);
    if (*v==A1_LIMIT) return fail(r,"site visit");
    ++*v;
#ifdef LOOM_A3
    r->im->visits[i]=*v; /* so that every later reader finds this visit's number at its own node */
#endif
#ifdef A1_OBSERVE
    r->current=i;
#endif
    event e={.i=i,.request={1,0},.cause=memory_guard};
#ifdef A1_PLANT_A17_PAD
    e.trace=r;
#endif
    key *k=NULL;
    line record={0};
    bool primitive=s->op>=ADD;
    if (!primitive) {
        if (s->op==LITERAL) {
#ifdef LOOM_A2
            e.box=r->literals[FIRST(r->im,i)];
#else
            for (size_t j=0;j<r->o->pool_count;++j)
                if (!strcmp(s->literal,r->o->pool[j].key)) e.box=r->pool[j];
#endif
        } else if (s->op==ENTRY) e.box=r->input;
        else if (s->op==LOCAL) {
            ticket *root=owner(r,f,f->cells+s->binding,s->binding,"read");
            if (!root) goto cancel;
            e.box=root->box;
        }
        if (s->op!=CALL && !e.box) { fail(r,a1_empty(i,true)); goto cancel; }
        if (e.box && !live(e.box)) { fail_holder(r,e.box,"pool","read"); goto cancel; }
    }
#ifndef A1_PLANT_G34_after_hold
    if (scheduled(r,i)) {
        /* The visit counts. There is no quote, so no check, hold or debit. */
        e.before=true; e.cause=r->o->stop_cause;
        if (!prepare_stop(r,f,&e)) goto cancel;
        e.state=HOST; r->controlled=true;
    } else
#endif
    if (primitive) {
#ifdef LOOM_A2
        if (!attempt(r,f,&e,&k)) goto cancel;
#else
        if (!arith(r,f,&e,&k)) goto cancel;
#endif
    } else {
        if (s->op==CALL && !check_call(r,f,i)) goto cancel;
        if (r->spent.w==SIZE_MAX) { A1_LIMITED(r,i,ACCOUNT,"account capacity"); goto cancel; }
        if (!a1_at_least(r->o->work,r->spent.w+1)) {
            e.deficit.w=1; e.state=WORK;
        } else {
            /* The level and the kind of edge fix the cause, so one line serves
               every stop after the hold. The limit itself acts after the hold. */
            bool deep=s->op==CALL && !tail && f->level==A1_DEPTH;
            if (deep) e.cause=stack_guard;
            if ((s->op==CALL || HOLDS(r,i)) && !prepare_stop(r,f,&e)) goto cancel;
#ifdef LOOM_A4
            /* A limit of the build, so it ends with exit 3 (E4-e). For a stop that the schedule orders here prepare_stop has set `controlled`. */
            if (deep) e.state=HOST; else
#else
            if (deep) { e.state=HOST; r->controlled=true; } else
#endif
            if (STOPPED(&e)) {} else
#ifdef A1_PLANT_DC2_twin
            if (s->op==CALL && f->level==50) {
                e.state=HOST;
                r->planted_guard=true;
                A1_OBS(r,A1_CONTROL,f->number==50 && r->activation==50 && *v==1 && argument(r,f,s,0)->box);
            } else
#endif
#if defined(A1_PLANT_CB3) || defined(A1_PLANT_CB3x)
            if (s->op==CALL) {
                e.state=HOST;
                r->planted_guard=true;
                A1_OBS(r,A1_CONTROL,r->activation==1 && r->depth==1 && *v==1 &&
                       argument(r,f,s,0)->box && argument(r,f,s,1)->box && argument(r,f,s,2)->box);
            } else
#endif
            if ((s->op==ENTRY || s->op==CALL) && r->activation==A1_LIMIT) {
                fail(r,"activation"); goto cancel;
            }
        }
    }
#ifdef LOOM_A3
    /* The record of the payment says it too. If there is no room for that record, the ready line of the memory guard goes out instead. */
    if (e.state==PAID && due(r,i,"commit")) { e.state=AFTER; e.cause=r->o->stop_cause; }
#endif
    if (e.state!=HOST) {
#ifdef A1_PLANT_G17_visit
        if (e.state==WORK) --*v;
#endif
        A1_WATCH(&record,r,e.state==WORK?6:e.state==CONSTRUCTION?7:
                  primitive?2:!i?3:s->op==LOCAL?8:9);
        a1_record(r,f,&e,&record);
        if (r->fault) goto cancel;
#ifdef LOOM_A2
        if (record.over || e.reads.over) { r->resource="record bytes"; goto cancel; }
#endif
        if (record.failed) {
#ifdef LOOM_A2
            if (!e.lined || (e.state!=PAID && e.state!=AFTER)) {
#else
            if ((!primitive && s->op!=CALL) || (e.state!=PAID && e.state!=AFTER)) {
#endif
                r->resource="record storage";
                goto cancel;
            }
#if defined(A1_FAIL_KIND) && A1_FAIL_KIND==2
            if (r->observation==1) {
                r->planted_guard=true;
                fprintf(stderr,"U7 1 %s PAID %llu 1\n",s->site,(unsigned long long)r->prefix);
            }
#endif
            e.state=HOST;
#ifdef LOOM_A3
            e.cause=memory_guard;
#endif
        }
    }
    if (e.state==PAID || e.state==AFTER) {
        size_t destination=s->dest;
#ifdef A1_PLANT_ED1
        if (s->op==LITERAL) { destination=1; A1_OBS(r,"dest-full-t1",f->cells[destination].box!=NULL); }
#endif
        cell *dest=NULL;
        producer *position=NULL;
        size_t idx=0;
        if (s->op==CALL) {
            position=landing(r,f,s);
            if (r->fault) goto cancel;
            if (r->prefix==A1_LIMIT) { fail(r,"commit ordinal"); goto cancel; }
        } else {
            dest=f->cells+destination;
            if (e.box->state!=PRIVATE && !live(e.box)) {
                fail_holder(r,e.box,cell_name(f,destination),"retain"); goto cancel;
            }
            if (e.box->refs==SIZE_MAX) { fail(r,"retain overflow"); goto cancel; }
#ifdef LOOM_A2
#ifdef LOOM_A4
            if (A1_FILLED(&e) && !fields_ready(r,&e,e.box)) goto cancel;
#else
            if (A1_FILLED(&e) && !fields_ready(r,e.box)) goto cancel;
#endif
#endif
            idx=preflight(r,f,destination,i,&position);
            if (idx==SIZE_MAX) goto cancel;
        }
#ifdef A1_PLANT_IX0D
        uint64_t old_formed=r->formed;
#endif
        commit(r,f,&e,dest,idx,k,&record,position);
#ifdef A1_PLANT_IX0D
        if (e.hit) A1_OBS(r,"advance-hit",r->formed==old_formed+1);
#endif
#ifdef A1_PLANT_A14
        if (e.state==AFTER) A1_OBS(r,"interrupt",r->published==r->prefix && dest->box);
#endif
        k=NULL;
    }
    if (e.state==HOST) {
        if (e.box && !e.box->refs) discard(r,e.box);
        e.box=NULL;
#ifdef LOOM_A4
        discard_parts(r,&e);
#endif
#ifndef LOOM_A3
        forget(k); k=NULL;
#ifdef LOOM_A2
        free(e.fresh); e.fresh=NULL;
#endif
#endif
    }
    r->stop=e.state; r->cause=e.cause;
#ifdef LOOM_NOTE
    a1_ended(r,&e);
#endif
    if (!r->pending.data) ++r->published;
    line *send=r->pending.data?&r->pending:e.state==HOST?&r->fallback:&record;
#ifdef LOOM_A3
    /* A stop has more lines, before the sweep and the projection, while its own is there: that no rule was tried, and the cuts. */
    if (a1_transport(r,send) && e.state!=PAID && (e.state!=WORK || s->op!=CALL || !ruled(r,s->callee) || a1_unreached(r,f,i))) a1_cut(r,f,send);
#else
    a1_transport(r,send);
#endif
    free(r->pending.data); r->pending=(line){0};
#ifdef A1_PLANT_CP3b
        if (r->prefix==5) {
            cell *saved=f->cells+1;
            ticket *entry=r->im->tickets+saved->index;
            r->current=r->im->nodes[1].parent;
            A1_OBS(r,A1_CONTROL,saved->gen==0 && entry->box && entry->gen==1 && saved->index==f->cells[s->dest].index);
            (void)owner(r,f,saved,1,"read");
            r->current=i;
        }
#endif
cancel:
    if (primitive && e.box && !e.box->refs) discard(r,e.box);
#ifdef LOOM_A4
    discard_parts(r,&e);
#endif
#ifndef LOOM_A3
    forget(k);
#ifdef LOOM_A2
    free(e.fresh);
#endif
#endif
    free(record.data); free(e.reads.data);
    return !r->fault && !r->resource && !r->transport_stop && e.state==PAID;
}
bool a1_step(run *r,activation *f,size_t i) { return event_step(r,f,i,false); }
/* The paid event of a self tail call. It needs no new frame, so no depth test. */
bool a1_tail(run *r,activation *f,size_t i) { return event_step(r,f,i,true); }
#ifdef LOOM_A2
/* How many children a form has. For a call and a tuple the row says it. */
static size_t children(const node *p) {
#ifdef LOOM_A3
    if (p->op>=ANALYSIS) return p->arity; /* valid_analysis compares it with the arms, valid_rules with the heads */
#endif
    if (p->op==CALL || p->op==TUPLE) return p->arity;
#ifdef LOOM_A4
    if (A4_ROW(p->op)) return 2;
#endif
    if (p->op==LET || p->op==ADD || p->op==SUB || p->op==COMPARE || p->op==GET) return 2;
    return p->op==LENGTH || p->op==CASE;
}
#endif
#ifdef LOOM_A3
/* Two nodes can be one site: the copies of a shared operand. The first copy has the lower number and is its own first. */
static bool valid_copies(const image *im) {
    if (!im->first) return true;
    if (im->choice_faults) return false;
    for (size_t i=0;i<im->count;++i) {
        size_t k=im->first[i];
        const node *p=im->nodes+i;
        if (k>i || im->first[k]!=k) return false;
        const node *q=im->nodes+k;
        if (p->op!=q->op || p->arity!=q->arity || strcmp(p->site,q->site) || (p->literal && strcmp(p->literal,q->literal)) ||
            (p->callee && strcmp(p->callee,q->callee)) || p->choice!=q->choice || p->alternative!=q->alternative || p->heads!=q->heads) return false; /* rules stand once */
        for (size_t j=0;p->arms && j<p->alternative;++j)
            if (p->arms[j].number!=q->arms[j].number || strcmp(p->arms[j].name,q->arms[j].name)) return false;
    }
    return true;
}
#endif
/* G1 unary entry, G2 closed leaves, G3 ordered binary roles, G4 tree per definition. */
static bool valid(const image *im) {
    if (!im || !im->nodes || !im->subject || !im->profile || !im->definition || !im->binder ||
        im->count<2 || im->count>8000001 || !im->capacity) return false;
    /* All names first, since a site is compared with the next one and with its parent. */
    for (size_t i=0;i<im->count;++i)
        if (!im->nodes[i].occ || !im->nodes[i].site || !im->nodes[i].definition) return false;
    const node *entry=im->nodes;
    if (entry->op!=ENTRY || entry->parent || entry->position || entry->left ||
        entry->right || entry->literal || strcmp(entry->occ,"entry")) return false;
    for (size_t i=1;i<im->count;++i) {
        const node *p=im->nodes+i;
#ifdef LOOM_A3
        if (im->choice_faults) { /* only a list of the sites */
            if (p->op<LOCAL || p->op>ANALYSIS || (p->literal!=NULL)!=(p->op==LITERAL)) return false;
            continue;
        }
#endif
        if (p->op<LOCAL ||
#ifdef LOOM_A2
#ifdef LOOM_A3
            p->op>RULES ||
#else
            p->op>CASE ||
#endif
            (p->op==COMPARE && im->edition<3) || p->left || p->right || p->arity!=children(p) || (p->arity!=0)!=(p->args!=NULL) ||
            (p->op==CALL?!p->callee || !p->formals || !p->arity:p->callee || p->formals) ||
#else
            p->op>SUB ||
#endif
            (p->literal!=NULL)!=(p->op==LITERAL)) return false;
#ifdef LOOM_A2
        for (size_t j=0;j<p->arity;++j) {
            size_t child=p->args[j];
            if (!child || child>=i || im->nodes[child].parent!=i || im->nodes[child].position!=j+1) return false;
        }
        if (p->arity && p->args[p->arity-1]!=i-1) return false;
#else
        if (p->op>=LET) {
            if (!p->left || p->right!=i-1 || p->left>=p->right) return false;
            const node *a=im->nodes+p->left,*b=im->nodes+p->right;
            if (a->parent!=i || b->parent!=i || a->position!=1 || b->position!=2) return false;
        } else if (p->left || p->right) return false;
        if (p->op==CALL) {
            if (!p->callee || !p->args || !p->formals || !p->arity) return false;
            for (size_t j=0;j<p->arity;++j) {
                size_t child=p->args[j];
                if (!child || child>=i || im->nodes[child].parent!=i ||
                    im->nodes[child].position!=j+1) return false;
            }
        }
#endif
        if (!p->parent) {
            if (p->position || (i+1<im->count &&
                !strcmp(p->definition,im->nodes[i+1].definition))) return false;
        } else {
            if (!p->position || p->parent<=i || p->parent>=im->count) return false;
            const node *parent=im->nodes+p->parent;
            if (strcmp(parent->definition,p->definition)) return false;
#ifdef LOOM_A2
            if (!parent->args || p->position>parent->arity || parent->args[p->position-1]!=i) return false;
#else
            if (parent->op==CALL) {
                if (!parent->args || p->position>parent->arity || parent->args[p->position-1]!=i) return false;
            } else if (parent->op<LET || p->position>2 ||
                       (p->position==1?parent->left:parent->right)!=i) return false;
#endif
        }
    }
#ifdef LOOM_A2
    size_t literals=0;
    for (size_t i=1;i<im->count;++i) literals+=im->nodes[i].op==LITERAL;
#ifdef LOOM_A3
    for (size_t i=1;im->first && i<im->count;++i) literals-=im->nodes[i].op==LITERAL && im->first[i]!=i;
#endif
#ifdef LOOM_A4
    if (!im->written || im->written_count!=literals || im->edition!=4) return false;
#else
    if (!im->written || im->written_count!=literals || im->edition<2 || im->edition>3) return false;
#endif
    for (size_t i=0;i<literals;++i)
        if (im->written[i]>=im->count || im->nodes[im->written[i]].op!=LITERAL) return false;
#endif
#ifdef LOOM_A3
#ifdef LOOM_A4
    if (!im->choices || im->choice_count<A1_BUILT_IN || (im->choice_faults==1)!=(im->report[0]!=NULL)) return false;
#else
    if (im->edition!=3 || !im->choices || im->choice_count<A1_BUILT_IN || (im->choice_faults==1)!=(im->report[0]!=NULL)) return false;
#endif
    if (!im->subjects!=!im->subject_count) return false;
    size_t rules=0;
    for (size_t i=0;i<im->count;++i) {
        const node *p=im->nodes+i;
        if (!valid_tag(im,p) || !valid_rules(im,p) || (!im->choice_faults && !valid_analysis(im,p))) return false;
        if (p->op==RULES && (rules==im->ruled_count || im->ruled[rules++]!=i)) return false;
    }
    if (rules!=im->ruled_count) return false;
    if (!valid_copies(im)) return false;
#endif
    return true;
}
#ifdef LOOM_A3
#define STRUCTURAL(op) ((op)==LET || (op)>=ANALYSIS)
/* The offer states the declarations again, in either form. */
static bool same_declarations(const image *im,const m1_offer *o) {
    if (im->declared_count!=o->declared_count) return false;
    for (size_t i=0;i<o->declared_count;++i)
        if (strcmp(im->declared[i].name,o->declared[i].name) || strcmp(im->declared[i].count,o->declared[i].count)) return false;
    return true;
}
/* The target of a stop is a part of the document, so it is checked before any ground is counted (E3-e). */
static bool valid_schedule(const image *im,const m1_offer *o) {
    if (o->schedule) return !strcmp(o->schedule,"no-external-interruption");
    if ((strcmp(o->stop_after,"before-quote") && strcmp(o->stop_after,"hold") && strcmp(o->stop_after,"commit")) || !strcmp(o->stop_visit,"0")) return false;
    for (size_t i=0;i<im->count;++i)
        if (!STRUCTURAL(im->nodes[i].op) && !strcmp(im->nodes[i].definition,o->stop_definition) &&
            !strcmp(im->nodes[i].occ,o->stop_occurrence)) return true;
    return false;
}
#else
#define STRUCTURAL(op) ((op)==LET)
#ifndef LOOM_A2
/* A sum or a difference is a form of the starts with a reading, and b13-pair and a1-add-pair have no other starts. A start of
   b11-pair has admission_mode, and no offer of this edition can have that. */
static bool valid_reading(const image *im,const m1_offer *o) {
    if (!strcmp(o->profile,"b11-pair")) return false;
    /* The reference runs these two. Edition 1 doesn't have them, and their event lines need start_context.choices (OPEN-ITEM.md, F4). */
    if (!strcmp(o->profile,"b4-pair") || !strcmp(o->profile,"b8-pair")) return false;
    if (o->reading) { /* its key is the batch, a slash, the start, an at sign, and the name of an edition */
        /* Its definitions are unary. The image sees that only of one that is called. The emitter checks all. */
        for (size_t i=1;i<im->count;++i) if (im->nodes[i].op==CALL && im->nodes[i].arity!=1) return false;
        size_t b=strlen(o->batch),s=strlen(o->start);
        const char *k=o->fixture_key;
        return k && !strncmp(k,o->batch,b) && k[b]=='/' && !strncmp(k+b+1,o->start,s) && k[b+1+s]=='@' && k[b+s+2];
    }
    if (!strcmp(o->profile,"b13-pair") || !strcmp(o->profile,"a1-add-pair")) return false;
    for (size_t i=1;i<im->count;++i)
        if (im->nodes[i].op==ADD || im->nodes[i].op==SUB) return false;
    return true;
}
#endif
/* The one scheduled stop of A-1, at a site that has an event. A sum has one only in a1-add-pair, the only profile with its row. */
static bool valid_schedule(const image *im,const m1_offer *o) {
    if (o->schedule) return !strcmp(o->schedule,"no-external-interruption");
    if (!o->stop_after || !o->stop_cause || !o->stop_definition || !o->stop_occurrence || !o->stop_visit ||
        !o->reading || strcmp(o->stop_after,"before-quote") || !strcmp(o->stop_visit,"0")) return false;
    for (size_t i=0;i<im->count;++i)
        if (im->nodes[i].op!=LET && (im->nodes[i].op!=ADD || !strcmp(o->profile,"a1-add-pair")) &&
            !strcmp(im->nodes[i].definition,o->stop_definition) &&
            !strcmp(im->nodes[i].occ,o->stop_occurrence)) return true;
    return false;
}
#endif
#ifdef LOOM_A4
/* An offer that is for this image and still isn't taken: is the start at fault? Another observer or a sink that can't be set is no fault of it. */
static bool faulty(const image *im,const m1_offer *o) {
    return !valid_schedule(im,o) || !same_declarations(im,o) || strcmp(o->scope,"serial-root") || strcmp(o->export_name,"b") ||
        strcmp(o->hash,"H0") || strcmp(o->canonical,"K0");
}
#endif
m1_status m1_program_run(const m1_offer *o,FILE *sink,const char **why) {
    const image *im=a1_image();
    run r={.im=im,.o=o,.sink=sink};
    m1_status status=M1_INVALID;
    if (!valid(im)) { *why="Admission shape"; return M1_INVALID; }
    r.result=im->projection;
#ifdef LOOM_A4
    bool refused=false; /* the document, by a rule of the edition. A fault of the image has the same exit */
#define REFUSED(x) refused=(x)
#else
#define REFUSED(x) (void)0
#endif
    if (_setmode(_fileno(sink),_O_BINARY)<0 ||
        strcmp(o->subject_sha256,im->subject) || strcmp(o->profile,im->profile) ||
        strcmp(o->canonical,"K0") || strcmp(o->hash,"H0") ||
        (strcmp(o->observer,"ordinary") && strcmp(o->observer,"linked-exact")) ||
        strcmp(o->export_name,"b") || strcmp(o->scope,"serial-root") ||
#ifdef LOOM_A3
        !same_declarations(im,o) ||
#elif defined LOOM_A2
        !o->schedule ||
#else
        !valid_reading(im,o) ||
#endif
        !valid_schedule(im,o)) {
        REFUSED(!strcmp(o->subject_sha256,im->subject) && !strcmp(o->profile,im->profile) && faulty(im,o));
        fail(&r,"image or offer"); goto done;
    }
#ifdef LOOM_A2
    catalogue entries={0};
    if (!check_catalogue(&r,&entries)
#ifdef LOOM_A3
        || !check_roots(&r,&entries)
#endif
        ) { REFUSED(!r.resource); free_catalogue(&entries); goto done; }
#else
    m1_status seeded=seed(&r);
    if (seeded!=M1_OK) {
        if (seeded==M1_INCOMPLETE) r.resource="catalogue storage";
        else fail(&r,"catalogue");
        goto done;
    }
#endif
    static char multiple[144]={1};
    unsigned grounds=0; const char *cause=NULL;
    if (!strcmp(o->observer,"linked-exact") && !strcmp(o->select_visit,"0")) {
        ++grounds; cause="visit-zero";
    }
    if (!strcmp(o->observer,"linked-exact")) {
        bool known=false,structural=false;
        for (size_t i=0;i<im->count;++i) {
            const node *s=im->nodes+i;
#ifdef LOOM_A3
            if (s->op==RULES) continue; /* no site of the program */
#endif
            if (strcmp(s->definition,o->select_definition)) continue;
            if (!strcmp(o->select_occurrence,"entry")) {
                known=true; structural=strcmp(s->definition,im->definition)!=0;
            } else if (!strcmp(s->occ,o->select_occurrence)) {
                known=true; structural=STRUCTURAL(s->op);
            }
        }
        if (!known || structural) {
            ++grounds; cause=known?"structural-selection":"unknown-occurrence";
        }
    }
    if (!o->work || !o->construction) { ++grounds; cause="missing-required-grant"; }
#ifdef LOOM_A2
    if (r.unmapped) { ++grounds; cause="unadmitted-handle"; }
    grounds+=im->choice_faults; /* in E2 each stands beside its site's missing row */
#ifdef LOOM_A3
    /* The program's own grounds were counted when the image was made, the missing rows of its profile among them. */
    if (im->choice_faults) cause="of the program";
    if (r.root_faults) { grounds+=r.root_faults; cause=r.found.cause; }
    /* The edition refuses this program without a record, whatever the grant is and whatever the value would be. */
    if (!grounds && im->screened) { REFUSED(true); free_catalogue(&entries); fail(&r,im->screened); goto done; }
#else
    bool whole=!strcmp(o->profile,"a2-pair"); /* else the profile has only the row of a tuple beyond A-1's plain ones */
    for (size_t i=1;i<im->count;++i) {
        operation op=im->nodes[i].op;
        if (op==CASE || (!whole && (op==ADD || op==SUB || op==COMPARE || op>TUPLE))) { ++grounds; cause="missing-operation-row"; r.missing=i; }
    }
#endif
#else
    if (!r.input) { ++grounds; cause="unadmitted-handle"; }
    bool add_profile=!strcmp(o->profile,"a1-add-pair");
    bool sub_profile=add_profile || !strcmp(o->profile,"b13-pair");
    if (o->reading && !sub_profile) {
        ++grounds; cause="unresolvable-profile";
    } else if (!o->reading && !sub_profile && strcmp(o->profile,"b2-pair") &&
               strcmp(o->profile,"b3-pair") && strcmp(o->profile,"b4-pair") && strcmp(o->profile,"b8-pair")) {
        ++grounds; cause="unknown-profile";
    } else {
#ifndef A1_PLANT_A7
        for (size_t i=1;i<im->count;++i) {
            operation op=im->nodes[i].op;
            if (((op==CALL || op==LET) && !sub_profile && strcmp(o->profile,"b3-pair")) ||
                (op==ADD && !add_profile) || (op==SUB && !sub_profile)) {
                ++grounds; cause="missing-operation-row"; r.missing=i;
            }
        }
#endif
    }
#endif
#ifdef LOOM_A2
    bool made=grounds || install(&r,&entries);
    free_catalogue(&entries);
#ifdef LOOM_A4
    /* The reader has taken both as naturals without leading zeros, so only room can be missing. close_run gives them back. */
    if (made && !grounds && (m1_nat_parse(&r.work,o->work)!=NAT_OK || m1_nat_parse(&r.construction,o->construction)!=NAT_OK)) {
        r.resource="memory guard"; made=false;
    }
#endif
    if (!made) goto done;
#endif
    if (grounds>1) {
        snprintf(multiple,sizeof multiple,"the start has %u pre-entry faults; the pages fix no order among them, so no report is defined",grounds);
        REFUSED(true); fail(&r,multiple); goto done;
    }
    if (grounds) status=a1_report(&r,cause)?M1_REPORT:M1_INCOMPLETE;
    else status=a1_root(&r);
done:
#ifdef LOOM_NOTE
    r.published=0; /* no line was made */
#endif
    live_transport(r.published,r.transport_stop);
    close_run(&r); /* before the status: close can meet the first fault */
    if (r.fault) status=M1_INVALID;
    else if (r.resource || r.transport_stop) {
        status=M1_INCOMPLETE;
#if defined(A1_SEND_RECORD) || (defined(A1_FAIL_KIND) && A1_FAIL_KIND!=2)
        if (r.observation==1) status=M1_INJECTED;
#endif
        r.fault=r.transport_stop?"record transport":r.resource;
    } else if (status==M1_DONE && r.stop==HOST && !r.planted_guard && !r.controlled) {
        status=M1_INCOMPLETE;
        r.fault="memory guard";
#ifdef LOOM_A4
        if (r.cause==stack_guard) r.fault=stack_guard;
#endif
    }
#ifdef LOOM_A4
    if (refused && status==M1_INVALID) fprintf(stderr,"refused: %s\n",r.fault); /* E4-e: exit 2 alone doesn't say so. The child's own line follows */
    if (r.first_limit.kind) {
        fprintf(stderr,"loom limit: %s at %s visit %llu\n",a4_limit_name(r.first_limit.kind),r.first_limit.site,(unsigned long long)r.first_limit.visit);
    }
#endif
#ifdef LOOM_NOTE
    if (status==M1_DONE && r.stop==HOST && !r.end.ordered) { status=M1_INCOMPLETE; r.fault=r.cause; } /* a limit of this program, in any edition */
    if (!a1_note(&r,status,cause) && (status==M1_DONE || status==M1_REPORT)) { status=M1_INCOMPLETE; r.fault="note transport"; }
#endif
    *why=r.fault;
    return status;
}
