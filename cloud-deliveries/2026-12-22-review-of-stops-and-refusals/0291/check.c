/* Offers for the check, three answers each: today's code, the new code, and an oracle that knows neither index.
   check enum N | nats | shapes N | full | random SEED COUNT MOST | storage | hunt (a mutant as the new side: the smallest offer that shows it) */
#include "harness.h"
#include <stdlib.h>
#include <string.h>
#include <time.h>
typedef struct { m1_natural_entry e[64]; const char *slot[256]; size_t n,slots; m1_admission a[16]; size_t admissions; const char *literal[8]; size_t literals;
    const char *reserved[8]; size_t reserveds; const char *offered; } offer;
static node nodes[9]; static size_t written[8]={1,2,3,4,5,6,7,8};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"},{"b","3"}};
static image im={.subject="",.profile="a3b-pair",.definition="d",.binder="p",.capacity=1,.nodes=nodes,.written=written,.edition=3,.choices=choices,.choice_count=5,.declared=choices+3,.declared_count=2};
static const char *const places[]={"d","d1","d2","d3","d4","d5","d6","d7","d8"};
/* As the decoder does, every occurrence of a text gets an address of its own. */
static char fresh[1<<17]; static size_t used;
static const char *own(const char *s) { size_t z=strlen(s)+1; if (used+z>sizeof fresh) abort(); char *p=memcpy(fresh+used,s,z); used+=z; return p; }
static m1_offer dress(const offer *f) { /* each literal is the body of a definition of its own. With no literal there is one read of a local */
    static offer g; g=*f; used=0;
    for (size_t i=0;i<g.n;++i) g.e[i].key=own(f->e[i].key);
    for (size_t i=0;i<g.slots;++i) g.slot[i]=own(f->slot[i]);
    for (size_t i=0;i<g.admissions;++i) g.a[i]=(m1_admission){own(f->a[i].handle),own(f->a[i].reference)};
    for (size_t i=0;i<g.reserveds;++i) g.reserved[i]=own(f->reserved[i]);
    nodes[0]=(node){.occ="entry",.site="d.entry",.definition="d"};
    nodes[1]=(node){.occ="n",.site="d1.n",.definition="d1",.op=LOCAL};
    for (size_t i=0;i<f->literals;++i) nodes[i+1]=(node){.occ="n",.site="s",.definition=places[i+1],.op=LITERAL,.literal=own(f->literal[i])};
    im.count=f->literals?f->literals+1:2; im.written_count=f->literals;
    return (m1_offer){.pool=g.e,.pool_count=g.n,.slots=g.slot,.slot_count=g.slots,.admissions=g.a,.admission_count=g.admissions,
        .builtin=g.reserved,.builtin_count=f->reserveds,.offered=f->offered};
}
static size_t render(const offer *f,char *b,size_t z) { /* the members of the offer as they are written */
    size_t k=0;
#define W(...) k+=(size_t)snprintf(b+k,k<z?z-k:0,__VA_ARGS__)
    W("{\"pool\":{");
    for (size_t i=0;i<f->n;++i) {
        const m1_natural_entry *e=f->e+i;
        W("%s\"%s\":",i?",":"",e->key);
        if (e->decimal) W("%s",e->decimal);
        else if (e->bits) W("[\"natural\",%zu,\"%s\"]",strlen(e->bits),e->bits);
        else if (e->choice) W("[\"case\",\"%s\",%s,%s,\"%s\"]",e->choice,e->count,e->number,f->slot[e->first]);
        else { W("[\"tuple\",["); for (size_t j=0;j<e->arity;++j) W("%s\"%s\"",j?",":"",f->slot[e->first+j]); W("]]"); }
    }
    W("},\"admissions\":["); for (size_t i=0;i<f->admissions;++i) W("%s[\"%s\",\"%s\"]",i?",":"",f->a[i].handle,f->a[i].reference);
    W("],\"offered\":\"%s\",\"literals\":[",f->offered); for (size_t i=0;i<f->literals;++i) W("%s\"%s\"",i?",":"",f->literal[i]);
    W("],\"builtin_pool\":["); for (size_t i=0;i<f->reserveds;++i) W("%s\"%s\"",i?",":"",f->reserved[i]);
    W("]}");
    return k;
}
/* ---- The oracle. Every finished entry is written out as a term to its leaves, and compared with every finished one before it. Its walk is a
   recursion over texts: no number of an entry, no hash, no order. */
enum { VALID,LABEL,HANDLE,SLOT,CYCLE,VALUE,TARGET,LITERAL_,RESERVED,CAPPED,KINDS };
static const char *const causes[]={NULL,"catalogue: a label occurs twice","catalogue: a handle occurs twice","catalogue: a slot names no entry","catalogue: an entry contains itself",
    "catalogue: two entries hold one value","catalogue: a handle names no entry","catalogue: a literal names no entry","catalogue: a reserved label names no entry",NULL};
static struct { char *term[64]; bool open[64]; size_t at,slot; bool placed; } w;
static size_t by_label(const offer *f,const char *t) { for (size_t i=0;i<f->n;++i) if (!strcmp(f->e[i].key,t)) return i; return SIZE_MAX; }
static char *number_term(const m1_natural_entry *e) { /* binary digits, the lowest first, from either spelling: a decimal is halved as a text */
    if (e->bits) { char *t=malloc(strlen(e->bits)+3); sprintf(t,"N%s;",e->bits); return t; }
    size_t n=strlen(e->decimal),k=1; char *d=strdup(e->decimal),*t=malloc(4*n+4); t[0]='N';
    for (;;) {
        unsigned rest=0; bool more=false;
        for (size_t i=0;i<n;++i) { unsigned v=rest*10+(unsigned)(d[i]-'0'); d[i]=(char)('0'+v/2); rest=v%2; more|=v/2!=0; }
        t[k++]=(char)('0'+rest);
        if (!more) break;
    }
    t[k++]=';'; t[k]=0; free(d); return t;
}
static int finish(const offer *f,size_t i) {
    const m1_natural_entry *e=f->e+i;
    char *t;
    w.open[i]=true;
    if (e->decimal || e->bits) t=number_term(e);
    else {
        size_t size=64; t=malloc(size);
        size_t k=e->choice?(size_t)snprintf(t,size,"C%s,%s,%s(",e->choice,e->count,e->number):(size_t)snprintf(t,size,"T(");
        for (size_t j=0;j<e->arity;++j) {
            size_t c=by_label(f,f->slot[e->first+j]);
            int bad=0;
            if (c==SIZE_MAX) bad=SLOT; else if (w.open[c]) bad=CYCLE;
            if (bad) { w.at=i; w.slot=j; w.placed=true; free(t); return bad; }
            if (!w.term[c]) { bad=finish(f,c); if (bad) { free(t); return bad; } }
            size_t z=strlen(w.term[c]);
            if (k+z+3>1u<<20) { free(t); return CAPPED; }
            if (k+z+3>size) t=realloc(t,size=2*(k+z+3));
            memcpy(t+k,w.term[c],z); k+=z;
        }
        t[k++]=')'; t[k]=0;
    }
    for (size_t j=0;j<f->n;++j) if (w.term[j] && !strcmp(w.term[j],t)) { free(t); w.at=i; w.slot=e->arity; w.placed=true; return VALUE; }
    w.term[i]=t; w.open[i]=false;
    return VALID;
}
static int judge(const offer *f) {
    memset(w.open,0,sizeof w.open); w.placed=false;
    for (size_t i=0;i<f->n;++i) for (size_t j=0;j<i;++j) if (!strcmp(f->e[i].key,f->e[j].key)) return LABEL;
    for (size_t i=0;i<f->admissions;++i) for (size_t j=0;j<i;++j) if (!strcmp(f->a[i].handle,f->a[j].handle)) return HANDLE;
    int v=VALID;
    for (size_t i=0;!v && i<f->n;++i) if (!w.term[i]) v=finish(f,i);
    for (size_t i=0;i<f->n;++i) { free(w.term[i]); w.term[i]=NULL; }
    if (v) return v;
    for (size_t i=0;i<f->admissions;++i) if (by_label(f,f->a[i].reference)==SIZE_MAX) return TARGET;
    for (size_t i=0;i<f->literals;++i) if (by_label(f,f->literal[i])==SIZE_MAX) return LITERAL_;
    for (size_t i=0;i<f->reserveds;++i) if (by_label(f,f->reserved[i])==SIZE_MAX) return RESERVED;
    return VALID;
}
/* ---- One offer. */
static seen one,two;
static void open_seen(seen *s) {
    s->entry=calloc(MOST,8); s->next=calloc(MOST,8); s->above=calloc(MOST,8); s->literal=calloc(MOST,8); s->reserve=calloc(MOST,8); s->state=calloc(MOST,sizeof(int));
}
static bool same(const char *a,const char *b) { return a==b || (a && b && !strcmp(a,b)); }
static bool alike(const seen *a,const seen *b) {
    return a->ok==b->ok && same(a->fault,b->fault) && same(a->resource,b->resource) && a->unmapped==b->unmapped && a->zero==b->zero && a->offered==b->offered &&
        !memcmp(a->entry,b->entry,a->slots*8) && !memcmp(a->next,b->next,a->n*8) && !memcmp(a->above,b->above,a->n*8) && !memcmp(a->state,b->state,a->n*sizeof(int)) &&
        !memcmp(a->literal,b->literal,a->literals*8) && !memcmp(a->reserve,b->reserve,a->reserved*8);
}
static bool agrees(const offer *f,int v,const seen *s) { /* with the oracle: the cause, the place of the fault, and every resolved label */
    if (!same(s->fault,causes[v]) || s->resource || s->ok!=(v==VALID)) return false;
    if (v==VALUE || v==SLOT || v==CYCLE) { /* the open entry that is above no other open one */
        for (size_t i=0;i<f->n;++i) if (s->state[i]==1) {
            bool last=true;
            for (size_t j=0;j<f->n;++j) if (s->state[j]==1 && s->above[j]==i+1) last=false;
            if (last && (i!=w.at || s->next[i]!=w.slot)) return false;
        }
    }
    if (v!=VALID) return true;
    for (size_t j=0;j<f->slots;++j) if (s->entry[j]!=by_label(f,f->slot[j])) return false;
    for (size_t j=0;j<f->literals;++j) if (s->literal[j]!=by_label(f,f->literal[j])) return false;
    for (size_t j=0;j<f->reserveds;++j) if (s->reserve[j]!=by_label(f,f->reserved[j])) return false;
    bool mapped=false;
    for (size_t i=0;i<f->admissions;++i) if (!strcmp(f->a[i].handle,f->offered)) { mapped=true; if (s->offered!=by_label(f,f->a[i].reference)) return false; }
    return s->unmapped!=mapped;
}
static unsigned long total,kinds[KINDS],differ,wrong,broken,tallest[3];
static int hunting; static struct { size_t cost[4]; char text[8192]; char says[200]; bool any; unsigned long found; } shown[2],best; /* by the answer, by the shape of the tree alone */
static const char *says(const char *want,const seen *s) { return s->resource?s->resource:s->fault?s->fault:want?"accepted":"accepted, with other resolved labels"; }
static void judge_one(const offer *f) {
    static char text[8192];
    int v=judge(f);
    ++total; ++kinds[v];
    if (v==CAPPED) return;
    m1_offer o=dress(f);
    new_check(&im,&o,&two);
    if (hunting) {
        bool right=agrees(f,v,&two);
        if (right && !two.bad) return;
        best=shown[right]; ++best.found;
        size_t cost[4]={f->n,f->slots+f->admissions+f->literals+f->reserveds,0,0};
        bool dearer=best.any && (cost[0]>best.cost[0] || (cost[0]==best.cost[0] && cost[1]>best.cost[1]));
        if (!dearer) {
            cost[2]=render(f,text,sizeof text);
            if (!best.any || cost[0]!=best.cost[0] || cost[1]!=best.cost[1] || cost[2]<best.cost[2]) {
                memcpy(best.cost,cost,sizeof cost); strcpy(best.text,text); best.any=true;
                snprintf(best.says,sizeof best.says,"%s | %s",causes[v]?causes[v]:"accepted",right?"the same answer, a tree out of balance":says(causes[v],&two));
            }
        }
        shown[right]=best;
        return;
    }
    today_check(&im,&o,&one);
    for (int i=0;i<3;++i) if (two.height[i]>tallest[i]) tallest[i]=two.height[i];
    broken+=two.bad!=0;
    if (!agrees(f,v,&one)) { if (!wrong++) { render(f,text,sizeof text); printf("TODAY AGAINST ORACLE: %s: %s, today %s\n",text,causes[v]?causes[v]:"valid",one.fault?one.fault:"valid"); } }
    if (!alike(&one,&two)) { if (!differ++) { render(f,text,sizeof text); printf("TODAY AGAINST NEW: %s: %s, %s\n",text,one.fault?one.fault:"valid",two.fault?two.fault:two.resource?two.resource:"valid"); } }
}
static void report(const char *what) {
    if (hunting) return;
    printf("%s: %lu offers; today against oracle %lu differences, new against today %lu, broken orders %lu, tallest %lu %lu %lu\n",what,total,wrong,differ,broken,tallest[0],tallest[1],tallest[2]);
    printf("   valid %lu",kinds[VALID]);
    for (int k=LABEL;k<=RESERVED;++k) printf(", %s %lu",causes[k]+sizeof "catalogue: "-1,kinds[k]);
    printf(", capped %lu\n",kinds[CAPPED]);
    total=wrong=differ=broken=0; memset(kinds,0,sizeof kinds); memset(tallest,0,sizeof tallest);
}
/* ---- The offers. */
static const char *const letters[]={"a","b","c","d","e","f","g","h","i","j"};
static const char *reference(size_t n,size_t i) { return i<n?letters[i]:"z"; }
static const char p32[]="000000000000000000000000000000001";
static const m1_natural_entry naturals[]={{.decimal="0"},{.bits="0"},{.decimal="1"},{.bits="1"},{.decimal="4294967296"},{.bits=p32}};
static const m1_natural_entry cases[]={{.choice="a",.count="2",.number="0"},{.choice="b",.count="2",.number="0"},{.choice="a",.count="3",.number="0"},{.choice="a",.count="2",.number="1"}};
static size_t kinds_of(size_t n) { size_t r=n+1; return 6+1+r+r*r+4*r; }
static void put(offer *f,const char *label,size_t code,size_t n) {
    size_t r=n+1;
    m1_natural_entry e={0};
    if (code<6) e=naturals[code];
    else if ((code-=6)<1+r+r*r) {
        size_t arity=code?code<1+r?1:2:0,rest=code?arity==1?code-1:code-1-r:0;
        for (size_t j=0;j<arity;++j) { f->slot[f->slots+j]=reference(n,rest%r); rest/=r; }
        e.arity=arity;
    } else { code-=1+r+r*r; e=cases[code/r]; e.arity=1; f->slot[f->slots]=reference(n,code%r); }
    e.first=f->slots; e.key=label; f->slots+=e.arity;
    f->e[f->n++]=e;
}
static void roots(offer *f,size_t n,bool all) {
    size_t r=n+1;
    if (!all) { f->a[0]=(m1_admission){"h","a"}; f->admissions=1; f->offered="h"; judge_one(f); return; }
    static const char *const handles[]={"h","k"};
    for (size_t count=0;count<3;++count) for (size_t x=0;x<(count?2*r:1);++x) for (size_t y=0;y<(count==2?2*r:1);++y) {
        f->admissions=count;
        f->a[0]=(m1_admission){handles[x/r],reference(n,x%r)}; f->a[1]=(m1_admission){handles[y/r],reference(n,y%r)};
        for (size_t l=0;l<=r;++l) for (size_t b=0;b<=r;++b) for (int k=0;k<2;++k) {
            f->literals=l>0; f->literal[0]=reference(n,l-1); f->reserveds=b>0; f->reserved[0]=reference(n,b-1); f->offered=handles[k];
            judge_one(f);
        }
    }
}
/* Every list of n entries over the 13+5n+... contents of `kinds_of`, every pattern of equal labels, the references among the n letters and one
   label that no entry has. For n<=2 with every short list of admissions, literals and reserved labels. */
static void enumerate(size_t n,size_t i,offer *f,const size_t *label,bool all) {
    if (i==n) { roots(f,n,all); return; }
    for (size_t code=0;code<kinds_of(n);++code) { size_t slots=f->slots; put(f,letters[label[i]],code,n); enumerate(n,i+1,f,label,all); --f->n; f->slots=slots; }
}
static void labels(size_t n,size_t i,size_t used,size_t *label,bool all) {
    if (i==n) { offer f={0}; enumerate(n,0,&f,label,all); return; }
    for (label[i]=0;label[i]<=used && label[i]<n;++label[i]) labels(n,i+1,used+(label[i]==used),label,all);
}
static void all_of(size_t n) { size_t l[8]={0,1,2,3}; if (n==4) { offer f={0}; enumerate(4,0,&f,l,false); } else labels(n,0,0,l,n<=2); } /* four: distinct labels only */
/* One to three entries, their labels any of seven texts: beginnings of one another, and bytes above 127. One of the seven is asked for. */
static void texts(void) {
    static const char *const t[]={"a","b","aa","ab","~","\xc3\xa9","\xc3\xa8"},*const number[]={"0","1","2"};
    for (size_t n=1;n<=3;++n) for (size_t code=0;code<(n==1?7:n==2?49:343);++code) for (size_t ask=0;ask<8;++ask) for (int side=0;side<2;++side) {
        offer f={.offered="h"}; size_t c=code;
        for (size_t i=0;i<n;++i,c/=7) if (side) f.a[f.admissions++]=(m1_admission){t[c%7],"a"}; else f.e[f.n++]=(m1_natural_entry){.key=t[c%7],.decimal=number[i]};
        if (side) { f.n=1; f.e[0]=(m1_natural_entry){.key="a",.decimal="0"}; if (ask<7) f.offered=t[ask]; } else if (ask<7) { f.literals=1; f.literal[0]=t[ask]; }
        judge_one(&f);
    }
}
/* Pairs of naturals of one to three limbs, each in two spellings. */
static void nats(void) {
    static const uint32_t limb[]={0,1,2,0x80000000u,0xffffffffu};
    static char dec[128][32],bit[128][100]; size_t n=0;
    for (int a=0;a<5;++a) for (int b=0;b<5;++b) for (int c=0;c<5;++c) {
        unsigned __int128 v=((unsigned __int128)limb[c]<<64)|((unsigned __int128)limb[b]<<32)|limb[a],u=v;
        char t[50]; size_t k=0; do { t[k++]=(char)('0'+(int)(u%10)); u/=10; } while (u);
        for (size_t i=0;i<k;++i) dec[n][i]=t[k-1-i];
        dec[n][k]=0; k=0; u=v; do { bit[n][k++]=(char)('0'+(int)(u&1)); u>>=1; } while (u); bit[n][k]=0; ++n;
    }
    for (size_t x=0;x<2*n;++x) for (size_t y=0;y<2*n;++y) {
        offer f={.n=2,.offered="h",.a={{"h","a"}},.admissions=1};
        f.e[0]=x<n?(m1_natural_entry){.key="a",.decimal=dec[x]}:(m1_natural_entry){.key="a",.bits=bit[x-n]};
        f.e[1]=y<n?(m1_natural_entry){.key="b",.decimal=dec[y]}:(m1_natural_entry){.key="b",.bits=bit[y-n]};
        judge_one(&f);
    }
}
/* Every order of n labels, entries 0..n-1, and each label asked for once, with one that is absent on either side of each; the last also
   as a repeated label. The contents come in the order of their values, so the third index is always filled in rising order here; `values`
   exchanges the two. */
static const char *const digits10[]={"0","1","2","3","4","5","6","7","8","9","10"};
static void orders(size_t n,size_t i,size_t *p,bool values) {
    if (i<n) { for (size_t j=i;j<n;++j) { size_t t=p[i]; p[i]=p[j]; p[j]=t; orders(n,i+1,p,values); t=p[i]; p[i]=p[j]; p[j]=t; } return; }
    static const char *const between[]={"A","aa","bb","cc","dd","ee","ff","gg","hh","ii"};
    offer f={.n=n,.offered="h",.admissions=1};
    for (size_t k=0;k<n;++k) f.e[k]=(m1_natural_entry){.key=letters[values?k:p[k]],.decimal=digits10[values?p[k]:k]};
    f.a[0]=(m1_admission){"h",letters[0]};
    f.e[n]=(m1_natural_entry){.key="t",.arity=n}; for (size_t k=0;k<n;++k) f.slot[k]=letters[k];
    f.slots=n; f.n=n+1; judge_one(&f);
    f.n=n; f.slots=0;
    if (!values) for (size_t k=0;k<=n;++k) { f.literals=1; f.literal[0]=between[k]; judge_one(&f); }
    f.literals=0; f.n=n+1;
    for (size_t k=0;k<n;++k) { /* one repeated label, or one repeated value */
        f.e[n]=values?(m1_natural_entry){.key="t",.decimal=digits10[k]}:(m1_natural_entry){.key=letters[k],.decimal="11"};
        judge_one(&f);
    }
    f.n=n;
    if (!values) { for (size_t k=0;k<n;++k) f.a[k]=(m1_admission){letters[p[k]],letters[0]}; f.admissions=n; f.offered=letters[n/2]; judge_one(&f); }
}
static void shapes(size_t n) { size_t p[10]; for (size_t i=0;i<n;++i) p[i]=i; orders(n,0,p,false); orders(n,0,p,true); }
static uint64_t state=1;
static size_t below(size_t n) { state^=state<<13; state^=state>>7; state^=state<<17; return (size_t)(state*UINT64_C(2685821657736338717)>>33)%n; }
static char store[1<<16]; static size_t stored;
static const char *keep(const char *s) { char *p=store+stored; strcpy(p,s); stored+=strlen(s)+1; return p; }
static void random_offer(offer *f,size_t most) {
    char t[200]; stored=0; *f=(offer){0};
    size_t n=1+below(most),rank[64];
    const char *label[64],*descriptor[]={"a","b","ab","A","option","\xc3\xa9"},*count[]={"2","3","20"},*number[]={"0","1","2","10"};
    static const char *const stem[]={"","x","xx","label-with-a-long-common-start-","\xc3\xa9","~"};
    for (size_t i=0;i<n;++i) { snprintf(t,sizeof t,"%s%zu",stem[below(6)],below(3)?i:i*7919); label[i]=keep(t); rank[i]=i; }
    for (size_t i=0;i<n;++i) { size_t j=below(n),x=rank[i]; rank[i]=rank[j]; rank[j]=x; }
    size_t place[64]; for (size_t i=0;i<n;++i) place[rank[i]]=i;
    size_t faults=below(4),values=1+below(3*n),deep=below(3);
    for (size_t i=0;i<n;++i) {
        m1_natural_entry e={.key=label[i],.first=f->slots};
        size_t k=below(8),r=rank[i];
        if (k<3 || (!r && k!=3)) {
            unsigned __int128 v=below(values); if (!below(3)) v=(v<<(32*(1+below(3))))|below(3); if (!below(5)) v=((unsigned __int128)below(4)<<96)|((unsigned __int128)below(2)<<32)|below(4);
            size_t z=0; char d[140]; bool bits=!below(3);
            do { d[z++]=(char)('0'+(int)(v%(bits?2:10))); v/=bits?2:10; } while (v); d[z]=0;
            if (!bits) for (size_t j=0;j<z/2;++j) { char x=d[j]; d[j]=d[z-1-j]; d[z-1-j]=x; }
            *(bits?&e.bits:&e.decimal)=keep(d);
        } else {
            e.arity=k<6?below(4):1; if (!r) e.arity=0;
            if (k>=6) { e.choice=descriptor[below(6)]; e.count=count[below(3)]; e.number=number[below(4)]; }
            for (size_t j=0;j<e.arity;++j) f->slot[f->slots++]=label[place[deep==0?r-1-below(r<3?r:3):below(r)]];
        }
        f->e[f->n++]=e;
    }
    f->admissions=1+below(4); for (size_t i=0;i<f->admissions;++i) { snprintf(t,sizeof t,"h%zu",i); f->a[i]=(m1_admission){keep(t),label[below(n)]}; }
    f->literals=below(4); for (size_t i=0;i<f->literals;++i) f->literal[i]=label[below(n)];
    f->reserveds=below(3); for (size_t i=0;i<f->reserveds;++i) f->reserved[i]=label[below(n)];
    f->offered=below(9)?f->a[below(f->admissions)].handle:"none";
    for (;faults;--faults) switch (below(9)) {
    case 0: f->e[below(n)].key=f->e[below(n)].key; break;
    case 1: f->a[below(f->admissions)].handle=f->a[below(f->admissions)].handle; break;
    case 2: if (f->slots) f->slot[below(f->slots)]="nowhere"; break;
    case 3: case 4: if (f->slots) f->slot[below(f->slots)]=f->e[below(n)].key; break;
    case 5: { size_t i=below(n),j=below(n); const char *key=f->e[i].key; f->e[i]=f->e[j]; f->e[i].key=key; break; } /* the slots are shared then */
    case 6: f->a[below(f->admissions)].reference="nowhere"; break;
    case 7: if (f->literals) f->literal[below(f->literals)]="nowhere"; break;
    default: if (f->reserveds) f->reserved[below(f->reserveds)]="nowhere"; break;
    }
}
/* The whole pre-entry part as the runtime runs it: the check, the walk of the roots, the pool, and the end. */
static void whole(const offer *f,unsigned long *count,unsigned long *bad,unsigned long *ends) {
    m1_offer o=dress(f);
    o.subject_sha256=""; o.profile="a3b-pair"; o.canonical="K0"; o.hash="H0"; o.observer="ordinary"; o.declared=im.declared; o.declared_count=2;
    o.export_name="b"; o.scope="serial-root"; o.schedule="no-external-interruption"; o.work="1"; o.construction="1";
    static char first[sizeof made]; const char *a=NULL,*b=NULL;
    made[0]=0; m1_status x=today_run(&o,stderr,&a); char text[200]; snprintf(text,sizeof text,"%s",a?a:""); strcpy(first,made);
    made[0]=0; m1_status y=new_run(&o,stderr,&b);
    ++*count; ++ends[x];
    if (x!=y || strcmp(text,b?b:"") || strcmp(first,made)) { if (!(*bad)++) { static char t[8192]; render(f,t,sizeof t); printf("WHOLE: %s: %d %s %s; %d %s %s\n",t,x,text,first,y,b?b:"",made); } }
}
static unsigned long reached[2],unclean;
static void storage(const offer *f,side_check *check,int side) { /* each place where storage can fail, in turn */
    m1_offer o=dress(f); seen s={0};
    for (long at=0;;++at) {
        fail_at=at; allocations=0; held=0;
        check(&im,&o,&s);
        bool hit=allocations>at;
        if (held) ++unclean;
        if (!hit) break;
        ++reached[side];
        if (s.ok || s.fault || !same(s.resource,"memory guard")) ++unclean;
    }
    fail_at=-1;
}
int main(int count,char **v) {
    open_seen(&one); open_seen(&two); the_image=&im;
    static ticket no_ticket; static cell no_cell; im.tickets=&no_ticket; im.projection=&no_cell;
    const char *mode=count>1?v[1]:"";
    if (!strcmp(mode,"enum")) { size_t n=(size_t)atoi(v[2]); all_of(n); char t[60]; snprintf(t,sizeof t,"every offer of %zu entries",n); report(t); }
    else if (!strcmp(mode,"nats")) { nats(); report("pairs of naturals"); }
    else if (!strcmp(mode,"texts")) { texts(); report("one to three labels, or handles, of seven texts"); }
    else if (!strcmp(mode,"shapes")) for (size_t n=1;n<=(size_t)atoi(v[2]);++n) { char t[60]; snprintf(t,sizeof t,"every order of %zu labels or values",n); shapes(n); report(t); }
    else if (!strcmp(mode,"random") || !strcmp(mode,"whole") || !strcmp(mode,"storage")) {
        state=strtoull(v[2],NULL,10)*2+1; unsigned long k=strtoul(v[3],NULL,10),done=0,bad=0,ends[8]={0}; size_t most=(size_t)atoi(v[4]);
        for (unsigned long i=0;i<k;++i) {
            static offer f; random_offer(&f,most);
            if (mode[0]=='r') judge_one(&f); else if (mode[0]=='w') whole(&f,&done,&bad,ends); else { storage(&f,today_check,0); storage(&f,new_check,1); }
        }
        if (mode[0]=='r') report("random offers");
        else if (mode[0]=='w') printf("whole starts: %lu, differences %lu; report %lu, invalid %lu, incomplete %lu, done %lu\n",done,bad,ends[M1_REPORT],ends[M1_INVALID],ends[M1_INCOMPLETE],ends[M1_DONE]);
        else printf("storage: %lu offers, %lu failed requests today, %lu new, unclean or misnamed %lu\n",k,reached[0],reached[1],unclean);
    } else if (!strcmp(mode,"hunt")) {
        hunting=1;
        nats(); texts(); for (size_t n=0;n<=3;++n) all_of(n);
        for (size_t n=1;n<=6;++n) shapes(n);
        if (!shown[0].any) all_of(4);
        if (!shown[0].any) { state=7; for (int i=0;i<200000;++i) { static offer f; random_offer(&f,40); judge_one(&f); } }
        for (int k=0;k<2;++k) printf("%s%lu of %lu\t%s\t%s",k?"\t":"",shown[k].found,total,shown[k].any?shown[k].says:"-",shown[k].any?shown[k].text:"-");
        printf("\n");
    } else if (!strcmp(mode,"climb")) { /* many labels in four orders: sorted, falling, from both ends inwards, and from the middle outwards: the least number whose answer is wrong */
        static char name[MOST][16]; static m1_natural_entry e[MOST]; static char value[MOST][16]; static const char *const order[]={"sorted","falling","inwards","outwards"};
        for (int i=0;i<MOST;++i) { snprintf(name[i],16,"%04d",i); snprintf(value[i],16,"%d",i); }
        for (int k=0;k<4;++k) {
            size_t top=0; const char *wrong_at="none"; char t[100];
            for (size_t n=1;n<=600;++n) {
                for (size_t i=0;i<n;++i) { size_t j=k==0?i:k==1?n-1-i:i%2?n-1-i/2:i/2; if (k==3) { j=n-1-i; j=j%2?n-1-j/2:j/2; } e[i]=(m1_natural_entry){.key=name[j],.decimal=value[i]}; }
                m1_admission a={"h",e[0].key}; offer none={0}; m1_offer o=dress(&none); o.pool=e; o.pool_count=n; o.admissions=&a; o.admission_count=1; o.offered="h";
                new_check(&im,&o,&two);
                if (two.height[0]>top) top=two.height[0];
                if (!two.ok) { snprintf(t,sizeof t,"at %zu: %s",n,two.resource?two.resource:two.fault); wrong_at=t; break; }
            }
            printf("   %s: tallest %zu, first wrong answer %s\n",order[k],top,wrong_at);
        }
    } else return 2;
    if (wrong || differ || broken || unclean) return 1;
    return 0;
}
