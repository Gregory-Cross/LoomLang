/* The reader of offers and the run behind it, on any bytes. child.c is included unchanged, with its main renamed.
   Each document goes two ways: through the body of main with buffers of the exact size (main's own buffer for the bytes can be larger), and,
   for one document in four, through main itself with standard input from memory.
   reader_dispatch.c, which build.py writes, holds the programs; the one whose subject digest stands in the document is run, else the first.
   READER_BATCH: a main that takes documents from standard input, each after its length in 4 bytes, low byte first. Else libFuzzer's entry. */
#define _GNU_SOURCE
#define main child_main
#include "child.c"
#undef main
#include "a1.h"
extern size_t reader_writes,reader_written,reader_allocations,reader_fail_at;
extern int reader_armed;
extern FILE *reader_copy;
void reader_live_reset(void);
const char *reader_live_fault(void);
extern const size_t reader_programs;
const image *reader_image(size_t);
extern size_t reader_current;

static FILE *nowhere;
static void reset(void) {
    const image *im=reader_image(reader_current);
    reader_live_reset();
    memset(im->tickets,0,im->capacity*sizeof *im->tickets);
    memset(im->visits,0,im->count*sizeof *im->visits);
    memset(im->projection,0,sizeof *im->projection);
    if (im->sets) memset(im->sets,0,im->set_count*sizeof *im->sets);
    if (im->positions) memset(im->positions,0,im->position_count*sizeof *im->positions);
#ifdef LOOM_A3
    if (im->subjects) memset(im->subjects,0,im->subject_count*sizeof *im->subjects);
#endif
    reader_written=0; reader_allocations=0;
}
static void choose(const unsigned char *data,size_t size) {
    reader_current=0;
    for (size_t k=0;k<reader_programs;++k)
        if (memmem(data,size,reader_image(k)->subject,64)) { reader_current=k; return; }
}
static void closed(const char *way) {
    const char *why=reader_live_fault();
    if (!why) return;
    fprintf(stderr,"harness: the account does not close (%s): %s\n",way,why);
    abort();
}
/* The lines of main from the text buffer to the end. `why` says how it ended. A text can lie in the offer, so it is copied. */
static m1_status direct(const unsigned char *data,size_t length,char *said,size_t room) {
    unsigned char *bytes=malloc(length);
    unsigned char *text=malloc(length+1);
    if (!bytes || !text) abort();
    memcpy(bytes,data,length);
    const char *why=NULL;
    m1_status status;
    wire w={.next=bytes,.end=bytes+length,.text=text};
    reset();
    reader_armed=1;
    if (!offer(&w)) {
        status=w.resource_error?M1_INCOMPLETE:M1_INVALID;
        why=w.resource_error?w.resource_error:"envelope";
    } else status=m1_program_run(&w.offer,stdout,&why);
    live_send(status,&w.offer);
    reader_armed=0;
    if (said) snprintf(said,room,"%s",why?why:"");
    if (w.text>text+length+1) { fprintf(stderr,"harness: text\n"); abort(); }
#ifdef LOOM_A2
    free(w.slots);
#endif
#ifdef LOOM_A3
    free(w.declared);
    free(w.builtin);
#endif
    free(w.admissions);
    free(w.pool);
    free(text);
    free(bytes);
    closed("direct");
    return status;
}
static int whole(const unsigned char *data,size_t length) {
    unsigned char *framed=malloc(length+1);
    if (!framed) abort();
    memcpy(framed,data,length); framed[length]='\n';
    FILE *in=stdin,*err=stderr;
    if (!nowhere) nowhere=fopen("/dev/null","w");
    stdin=fmemopen(framed,length+1,"rb");
    if (!stdin || !nowhere) abort();
    stderr=nowhere;
    reset();
    reader_armed=1;
    int code=child_main();
    reader_armed=0;
    fclose(stdin); stdin=in; stderr=err;
    free(framed);
    closed("main");
    if (code!=0 && code!=2 && code!=3) { fprintf(stderr,"harness: exit %d\n",code); abort(); }
    return code;
}
static uint64_t digest(const unsigned char *data,size_t size) {
    uint64_t h=UINT64_C(14695981039346656037);
    for (size_t i=0;i<size;++i) h=(h^data[i])*UINT64_C(1099511628211);
    return h^(h>>32);
}
#ifdef READER_BATCH
int main(int argc,char **argv) {
    unsigned char head[4];
    char said[400];
    bool copy=argc>1 && !strcmp(argv[1],"copy"),fails=argc>1 && !strcmp(argv[1],"refuse");
    if (argc>2) reader_writes=strtoull(argv[2],NULL,10);
    while (fread(head,1,4,stdin)==4) {
        size_t n=head[0]|(size_t)head[1]<<8|(size_t)head[2]<<16|(size_t)head[3]<<24;
        unsigned char *data=malloc(n?n:1);
        if (!data || fread(data,1,n,stdin)!=n) return 9;
        choose(data,n);
        char *out=NULL; size_t size=0;
        if (copy) reader_copy=open_memstream(&out,&size);
        reader_fail_at=0;
        m1_status s=direct(data,n,said,sizeof said);
        size_t writes=reader_written,allocations=reader_allocations;
        if (copy) { fclose(reader_copy); reader_copy=NULL; }
        if (fails) { /* each allocation of this run refused once */
            for (size_t k=1;k<=allocations && k<=400;++k) { reader_fail_at=k; direct(data,n,NULL,0); if (k<=40) whole(data,n); }
            reader_fail_at=0;
        }
        int code=whole(data,n);
        printf("%zu %d %d %zu %zu %zu %s\n",reader_current,(int)s,code,writes,allocations,size,said);
        if (copy) fwrite(out,1,size,stdout);
        free(out); free(data);
    }
    if (nowhere) fclose(nowhere);
    return 0;
}
#else
int LLVMFuzzerInitialize(int *argc,char ***argv) {
    (void)argc; (void)argv;
    if (getenv("READER_WRITES")) reader_writes=strtoull(getenv("READER_WRITES"),NULL,10);
    return 0;
}
int LLVMFuzzerTestOneInput(const uint8_t *data,size_t size) {
    static int refuse=-1;
    if (refuse<0) refuse=getenv("READER_REFUSE")!=NULL;
    if (!size || size>7999999) return 0;
    choose(data,size);
    uint64_t h=digest(data,size);
    reader_fail_at=refuse?h%61:0; /* 0: none. The bytes fix it, so a find repeats */
    if (!memchr(data,'\n',size)) direct(data,size,NULL,0);
    if ((h>>8)%4==0) whole(data,size);
    return 0;
}

/* The mutator. It works on the tokens and the values of a JSON text, and sometimes on its bytes. */
size_t LLVMFuzzerMutate(uint8_t *,size_t,size_t);
/* libFuzzer itself is not built for memory sanitizer, so what it writes looks unset. The test's input it marks itself; here we do. */
#if defined(__has_feature)
#if __has_feature(memory_sanitizer)
#include <sanitizer/msan_interface.h>
#define WRITTEN(p,n) __msan_unpoison(p,n)
#endif
#endif
#ifndef WRITTEN
#define WRITTEN(p,n) ((void)0)
#endif
static size_t bytes_changed(uint8_t *d,size_t n,size_t max) { WRITTEN(d,max); n=LLVMFuzzerMutate(d,n,max); WRITTEN(&n,sizeof n); WRITTEN(d,max); return n; }
static uint32_t state;
static uint32_t dice(uint32_t n) { state^=state<<13; state^=state>>17; state^=state<<5; return state%n; }
typedef struct { size_t from,to; } span;
#define SPANS 4096
static span tokens[SPANS],values[SPANS];
static size_t token_count,value_count;
static void scan(const uint8_t *d,size_t n) {
    size_t open[64],depth=0;
    token_count=value_count=0;
    for (size_t i=0;i<n && token_count<SPANS && value_count<SPANS;) {
        size_t j=i+1;
        if (d[i]=='"') { while (j<n && d[j]!='"') j+=d[j]=='\\' && j+1<n?2:1; if (j<n) ++j; }
        else if (d[i]>='0' && d[i]<='9') while (j<n && d[j]>='0' && d[j]<='9') ++j;
        if (j>n) j=n;
        tokens[token_count++]=(span){i,j};
        if (d[i]=='[' || d[i]=='{') { if (depth<64) open[depth++]=i; }
        else if (d[i]==']' || d[i]=='}') { if (depth) values[value_count++]=(span){open[--depth],j}; }
        else if (j>i+1 || (d[i]>='0' && d[i]<='9')) {
            /* a member is a value here too: "name":value starts at its name */
            values[value_count++]=(span){i,j};
        }
        i=j;
    }
}
static size_t replace(uint8_t *d,size_t n,size_t max,span at,const uint8_t *with,size_t k) {
    size_t cut=at.to-at.from;
    if (n-cut+k>max) return n;
    memmove(d+at.from+k,d+at.to,n-at.to);
    if (k) memcpy(d+at.from,with,k);
    return n-cut+k;
}
static const char *const words[]={
    "0","1","2","3","00","01","9","4294967295","4294967296","18446744073709551615","18446744073709551616","18446744073709551614","99999999999999999999999999",
    "\"\"","\"0\"","\"tuple\"","\"natural\"","\"case\"","\"option\"","\"order\"","\"truth\"","\"entry\"","\"hold\"","\"commit\"","\"before-quote\"",
    "\"no-external-interruption\"","\"linked-exact\"","\"ordinary\"","\"metered\"","null","[]","{}","[\"tuple\",[]]","[\"natural\",1,\"0\"]","[\"natural\",3,\"101\"]",
    "[\"natural\",3,\"100\"]","[\"case\",\"option\",2,0,\"E3empty\"]","[\"case\",\"order\",3,2,\"v0\"]","[\"case\",\"truth\",2,2,\"v0\"]","[\"tuple\",[\"v0\",\"v0\"]]",
    "[\"tuple\",[\"v1\",\"v0\"]]","{\"v0\":0}","{\"W\":1}","{\"selection\":[\"d0\",\"n0\",1],\"after\":\"before-quote\",\"cause\":\"x\"}","\"\\u0041\"","\"\\ud83d\\ude00\"","\"\\ud800\"",
    "\"\xc3\xa9\"","\"\xf0\x9f\x98\x80\"","\"\xed\xa0\x80\"","\"\xc0\x80\"","[[\"a\",2],[\"a\",3]]","{\"text\":\"s\",\"accept\":1,\"reject\":0}"};
static const char blank[]=" \t\r\n\v,:0\"";
size_t LLVMFuzzerCustomMutator(uint8_t *d,size_t n,size_t max,unsigned seed) {
    static uint8_t part[1u<<16];
    WRITTEN(d,max);
    state=seed?seed:1;
    for (uint32_t turns=1+dice(3);turns--;) {
        scan(d,n);
        uint32_t way=dice(16);
        if (way<2 || !value_count || token_count<3) { n=bytes_changed(d,n,max); if (!n) return 0; continue; }
        span v=values[dice((uint32_t)value_count)],u=values[dice((uint32_t)value_count)],t=tokens[dice((uint32_t)token_count)];
        if (way<5) { size_t k=u.to-u.from; if (k<=sizeof part) { memcpy(part,d+u.from,k); n=replace(d,n,max,v,part,k); } } /* a value for a value */
        else if (way<8) { const char *w=words[dice(sizeof words/sizeof *words)]; n=replace(d,n,max,v,(const uint8_t *)w,strlen(w)); }
        else if (way<10) { /* a value again beside itself, or with its comma away */
            size_t k=v.to-v.from;
            if (dice(2) && k+1<=sizeof part) { part[0]=','; memcpy(part+1,d+v.from,k); n=replace(d,n,max,(span){v.to,v.to},part,k+1); }
            else { if (v.to<n && d[v.to]==',') ++v.to; n=replace(d,n,max,v,NULL,0); }
        } else if (way<12) { /* a member again, with its name: from a quote over a colon to the value's end */
            size_t from=v.from;
            if (from>2 && d[from-1]==':') { --from; if (d[from-1]=='"') { --from; while (from && d[from-1]!='"') --from; if (from) --from; } }
            size_t k=v.to-from;
            if (k+1<=sizeof part) {
                part[0]=','; memcpy(part+1,d+from,k);
                if (dice(2) && k>2) part[2]=(uint8_t)('a'+dice(26)); /* under another name */
                n=replace(d,n,max,(span){v.to,v.to},part,k+1);
            }
        } else if (way==12) { part[0]=(uint8_t)blank[dice(sizeof blank-1)]; n=replace(d,n,max,(span){t.from,t.from},part,1); }
        else if (way==13) n=replace(d,n,max,t,NULL,0);
        else { /* the bytes of one value */
            size_t k=v.to-v.from,most=k+32;
            if (most<=sizeof part) { memcpy(part,d+v.from,k); k=bytes_changed(part,k,most); n=replace(d,n,max,v,part,k); }
        }
        if (!n) return 0;
    }
    return n;
}
#endif
