/* The library of rec.py: a compiled program that writes the whole record. Every line is made of fixed pieces of text, which stand in the program,
   and of short texts and numbers that are filled in. A value carries its name as text. Numbers below 2^63 only; storage is never given back. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
#include <sys/resource.h>
typedef uint64_t N;
#define IN static inline __attribute__((always_inline))
#define FN static __attribute__((noinline))
typedef struct { uint8_t n; char t[39]; } S;            /* a short text: a name, a pair */
typedef struct { uint32_t n; char t[252]; } O;          /* the text of a payment */
typedef struct { N v; S s; } R;                         /* a value: odd = number*2+1, else a block; and its name */
typedef struct { uint32_t kind,size,choice,alt; R f[]; } blk;
#define B(x) ((blk *)(x).v)
enum { TUPLE,CASE };
static N W,C,GW,GC,ord,act,formed,lines,bytes; static N cnt[];
static char out[1<<20],*p=out;
static S bal,initial_; static char *batch_,*context_; static N batch_n,context_n;
typedef struct { char *t; N n,size; } L; static L PA,PC,PP;         /* the waiting calls, constructions, operations: one text each */
static R EMPTY; static R ORDER[3]; static const char *const CHOICE[];
static __attribute__((noinline,cold,noreturn)) void uncovered(const char *s) { fprintf(stderr,"NOT COVERED %s\n",s); exit(8); }
static __attribute__((noinline)) void flush(void) { char *a=out; while (a<p) { long k=write(1,a,p-a); if (k<=0) exit(3); a+=k; } bytes+=p-out; p=out; }
IN void line(void) { if (__builtin_expect(p-out>(long)sizeof out-65536-(long)(PA.n+PC.n+PP.n),0)) { flush(); if (PA.n+PC.n+PP.n>900000) uncovered("depth"); } }
IN char *cs(char *q,const S *s) { memcpy(q,s->t,sizeof s->t); return q+s->n; }                /* copies more than counts: cheaper than asking */
FN char *co(char *q,const char *t,N n) { for (N i=0;i<n;i+=32) memcpy(q+i,t+i,32); return q+n; }
static const char two[]="00010203040506070809101112131415161718192021222324252627282930313233343536373839404142434445464748495051525354555657585960616263646566676869707172737475767778798081828384858687888990919293949596979899";
FN char *num(char *q,N x) {
    if (x<10) { *q=48+x; return q+1; }
    char b[24]; int i=24; while (x>=100) { i-=2; memcpy(b+i,two+2*(x%100),2); x/=100; } if (x>=10) { i-=2; memcpy(b+i,two+2*x,2); } else b[--i]=48+x;
    int n=24-i; memcpy(q,b+i,n); return q+n;
}
FN void pair(S *s,N a,N b) { char *q=s->t; *q++='['; q=num(q,a); *q++=','; q=num(q,b); *q++=']'; s->n=q-s->t; }
FN void name(S *s) { memcpy(s->t,"[\"formed\",",10); char *q=num(s->t+10,++formed); *q++=']'; s->n=q-s->t; }
IN N bits(N x) { return 64-(N)__builtin_clzll(x|1); }
IN N maxi(N a,N b) { return a>b?a:b; }
IN N mini(N a,N b) { return a<b?a:b; }
IN N H(const R *r) { return r->v&1?bits(r->v>>1):1; }
FN char *digits(char *q,N x) { N n=bits(x); for (N i=n;i--;) *q++=48+(x>>i&1); return q; }
static char *range_(char *q,N first,N last,int pos,const S *nm,const char *sweep,N sn) {
    if (q[-1]=='}') *q++=','; memcpy(q,"{\"first\":",9); q=num(q+9,first); memcpy(q,",\"last\":",8); q=num(q+8,last); memcpy(q,",\"position\":",12); q+=12; *q++=48+pos;
    memcpy(q,",\"reference\":",13); q=cs(q+13,nm); memcpy(q,",\"sweep\":\"",10); q+=10; memcpy(q,sweep,sn); q+=sn; *q++='"'; *q++='}'; return q;
}
#define RANGE(q,a,b,c,d,s) q=range_(q,a,b,c,d,s,sizeof s-1)
FN char *pend(char *q) {
    #define ONE(l,k) memcpy(q,k,sizeof k-1); q+=sizeof k-1; q=co(q,l.t,l.n); if (l.n) --q; *q++=']';
    ONE(PA,"[") if (PC.n) { ONE(PC,",\"pending_construction\":[") } if (PP.n) { ONE(PP,",\"pending_primitives\":[") } return q;
}
IN char *want(L *l,N more) { if (l->n+more+64>l->size) { l->size=2*l->size+more+4096; l->t=realloc(l->t,l->size); } return l->t+l->n; }
static char *heap_,*heap_end;
IN blk *block(uint32_t kind,N n) { N k=sizeof(blk)+n*sizeof(R); if (heap_+k>heap_end) { heap_=malloc(k+(1<<24)); heap_end=heap_+k+(1<<24); } blk *b=(blk *)heap_; heap_+=k; b->kind=kind; b->size=n; b->choice=b->alt=0; return b; }
/* --- the input file: batch, context, then the values, parts first */
static char *text_line(FILE *f,N *n) { char *s=NULL; size_t z=0; long k=getline(&s,&z,f); if (k<1) exit(4); s[--k]=0; *n=k; char *t=calloc(1,k+64); memcpy(t,s,k); free(s); return t; }
static void set(S *s,const char *t) { size_t n=strlen(t); if (n>38) uncovered("a long name"); memset(s,0,sizeof *s); memcpy(s->t,t,n); s->n=n; }
static R read_input(const char *path) {
    FILE *f=fopen(path,"r"); if (!f) exit(4); N n,m; batch_=text_line(f,&batch_n); context_=text_line(f,&context_n); if (fscanf(f,"%lu",&n)!=1) exit(4); R *x=calloc(n,sizeof *x); char nm[64],k;
    for (N i=0;i<n;++i) {
        if (fscanf(f," %63s %c",nm,&k)!=2) exit(4); set(&x[i].s,nm);
        if (k=='N') { if (fscanf(f,"%lu",&m)!=1) exit(4); x[i].v=2*m+1; }
        else { unsigned ch=0,al=0; if (k=='C') { if (fscanf(f,"%u%u",&ch,&al)!=2) exit(4); m=1; } else if (fscanf(f,"%lu",&m)!=1) exit(4);
            blk *b=block(k=='C'?CASE:TUPLE,m); b->choice=ch; b->alt=al; for (N j=0;j<m;++j) { N y; if (fscanf(f,"%lu",&y)!=1) exit(4); b->f[j]=x[y]; } x[i].v=(N)b; }
    }
    fclose(f); return x[n-1];
}
/* --- the last line */
static void access_(const R *r) {
    static int some; if (some++) *p++=','; line();
    p+=sprintf(p,"{\"access\":\"%s\",\"observer\":\"ordinary\",\"phase\":\"Projection\",\"reference\":%.*s}",r->v&1?"natural-payload":"construction-header",r->s.n,r->s.t); if (r->v&1) return;
    for (N i=0;i<B(*r)->size;++i) { R *g=&B(*r)->f[i]; line(); p+=sprintf(p,",{\"access\":\"construction-slot\",\"observer\":\"ordinary\",\"obtained_reference\":%.*s,\"phase\":\"Projection\",\"position\":%lu,\"reference\":%.*s}",g->s.n,g->s.t,i+1,r->s.n,r->s.t); access_(g); }
}
static void show(const R *r) {
    if (r->v&1) { p=num(p,r->v>>1); return; } blk *b=B(*r); line();
    if (b->kind==TUPLE) { p+=sprintf(p,"⟨"); for (N i=0;i<b->size;++i) { if (i) *p++=','; show(&b->f[i]); } p+=sprintf(p,"⟩"); } else { p+=sprintf(p,"%s.%u(",CHOICE[b->choice],b->alt); show(&b->f[0]); *p++=')'; }
}
static void project(const R *r) {
    line(); p+=sprintf(p,"{\"batch\":%s,\"kind\":\"public-projection\",\"observer\":\"ordinary\",\"private_projection_accesses\":[",batch_); access_(r);
    p+=sprintf(p,"],\"projection\":{\"later_readable_state\":{},\"public_actions\":[],\"result\":"); if (r->v&1) show(r); else { *p++='"'; show(r); *p++='"'; }
    const char *e=strstr(context_,",\"start_context\""); p+=sprintf(p,"},\"start\":%.*s}\n",(int)(e-context_),context_); ++lines; flush();
}
