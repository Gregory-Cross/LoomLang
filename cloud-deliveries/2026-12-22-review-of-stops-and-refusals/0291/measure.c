/* measure FAMILY N : one offer of N entries, both checks. Families: numerals, mixed, longlabels, deep (each holds the one before), powers (of two),
   places (labels whose places in today's table agree), digits (one numeral of N digits). In the build with -DTALLY the reads are counted. */
#include "harness.h"
#include <stdlib.h>
#include <string.h>
#include <time.h>
double today_numerals(const image *,const m1_offer *,double *); double new_numerals(const image *,const m1_offer *,double *);
size_t today_place(const char *); size_t new_place(const char *);
#ifndef TALLY
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return (double)t.tv_sec+1e-9*(double)t.tv_nsec; }
#endif
static char *text(const char *form,unsigned long v) { char b[300]; snprintf(b,sizeof b,form,v); return strdup(b); }
static char *power(size_t i) { /* 2^i, as decimal */
    size_t z=i/3+3,n=1; char *d=calloc(z,1); d[0]=1;
    for (;i;--i) { unsigned c=0; for (size_t j=0;j<n;++j) { unsigned v=2u*(unsigned)d[j]+c; d[j]=(char)(v%10); c=v/10; } if (c) d[n++]=(char)c; }
    for (size_t j=0;j<n/2;++j) { char x=d[j]; d[j]=d[n-1-j]; d[n-1-j]=x; }
    for (size_t j=0;j<n;++j) d[j]=(char)(d[j]+'0');
    return d;
}
static node nodes[2]={{.occ="entry",.site="d.entry",.definition="d"},{.occ="n",.site="d1.n",.definition="d1",.op=LOCAL}};
int main(int count,char **v) {
    if (count<3) return 2;
    static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"}};
    static size_t none; static image im={.subject="",.profile="a3b-pair",.definition="d",.binder="p",.nodes=nodes,.count=2,.capacity=1,.written=&none,.edition=3,.choices=choices,.choice_count=4};
    static ticket no_ticket; static cell no_cell; im.tickets=&no_ticket; im.projection=&no_cell; the_image=&im; quiet=1;
    const char *f=v[1]; size_t n=strtoul(v[2],NULL,10),slots=0,bytes=0;
    bool digits=!strcmp(f,"digits"); size_t length=n; if (digits) n=1;
    m1_natural_entry *e=calloc(n,sizeof *e); const char **slot=calloc(3*n+1,sizeof *slot);
    size_t size=16; while (size<2*n) size*=2;
    unsigned long tried=0;
    for (size_t i=0;i<n;++i) {
        e[i].first=slots;
        if (!strcmp(f,"places")) { char b[40]; do snprintf(b,sizeof b,"%lx",tried++); while (today_place(b)&(size-1)); e[i].key=strdup(b); }
        else e[i].key=text(!strcmp(f,"longlabels")?"a-library-of-theories/algebra/groups/finite/v%lu":"v%lu",i);
        if (digits) { char *d=malloc(length+1); for (size_t j=0;j<length;++j) d[j]=(char)('1'+j%9); d[length]=0; e[i].decimal=d; }
        else if (!strcmp(f,"powers")) e[i].decimal=power(i);
        else if (!strcmp(f,"mixed") && i>2 && i%2) {
            e[i].arity=i%4==1?2:1; if (i%4==3) { e[i].choice="a"; e[i].count="2"; e[i].number=i%8==3?"0":"1"; }
            slot[slots++]=e[i-1].key; if (i%4==1) slot[slots++]=e[i*7919%i].key;
        } else if (!strcmp(f,"deep") && i) { e[i].arity=1; slot[slots++]=e[i-1].key; }
        else e[i].decimal=text("%lu",(i*2654435761ul)%1099511627689ul);
        bytes+=strlen(e[i].key)+4; if (e[i].decimal) bytes+=strlen(e[i].decimal); else { bytes+=e[i].choice?20:11; for (size_t j=0;j<e[i].arity;++j) bytes+=strlen(slot[e[i].first+j])+3; }
    }
    if (!strcmp(f,"deep")) for (size_t i=0;i<n/2;++i) { m1_natural_entry x=e[i]; e[i]=e[n-1-i]; e[n-1-i]=x; } /* the walk goes to the bottom at once */
    m1_admission a={"h",e[0].key};
    m1_offer o={.pool=e,.pool_count=n,.slots=slot,.slot_count=slots,.admissions=&a,.admission_count=1,.offered="h"};
    side_check *check[2]={today_check,new_check};
    printf("%s %s: about %zu bytes of pool\n",f,v[2],bytes);
#ifdef TALLY
    static const char *const names[]={"today","new"};
    for (int s=0;s<2;++s) {
        seen x={0}; memset(&counted,0,sizeof counted); check[s](&im,&o,&x);
        printf("   %-5s %s; texts compared %zu (%zu bytes), numbers %zu (%zu limbs)",names[s],x.ok?"valid":x.fault?x.fault:x.resource,counted.texts,counted.text_bytes,counted.values,counted.limbs);
        if (s) printf(", heights %zu %zu %zu, broken %zu",x.height[0],x.height[1],x.height[2],x.bad);
        printf("\n");
    }
#else
    double took[2]={1e9,1e9},search=0,part=1e9; int runs=bytes<1000?20000:bytes<100000?500:15; const char *repeat=getenv("RUNS"); if (repeat) runs=atoi(repeat);
    for (int k=0;k<runs;++k) {
        for (int s=0;s<2;++s) { seen x={0}; double t=now(); check[(s+k)%2](&im,&o,&x); t=now()-t; if (!x.ok) return 1; if (t<took[(s+k)%2]) took[(s+k)%2]=t; }
        double t=today_numerals(&im,&o,k||digits?NULL:&search); if (t<part) part=t;
    }
    printf("   best of %d, in microseconds: today %.1f, new %.1f, of which the numerals %.1f; one search among the numerals %.2f\n",runs,took[0]*1e6,took[1]*1e6,part*1e6,search*1e6);
#endif
    return 0;
}
