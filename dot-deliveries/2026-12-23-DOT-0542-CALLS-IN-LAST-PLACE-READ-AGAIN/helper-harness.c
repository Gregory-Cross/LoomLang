/* Exact three helper bodies inserted by helper-test.py; independent minimal stub, not full runtime. */
#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#define LOOM_A3 1
#define LOOM_A4 1
#define A1_GUARD(name,code) code
#define N 40
typedef struct {void *box;size_t index,gen;} cell;
typedef struct {void *box;cell *holder;size_t ordinal,activation,payer;bool assigned;} ticket;
typedef struct {size_t arity,args[N],dest;} node;
typedef struct {size_t offset;} argument_set;
typedef struct {size_t ordinal;} position;
typedef struct {node nodes[2*N+4];ticket tickets[N];position positions[N];size_t capacity;} image;
typedef struct {size_t origin,call,number;cell cells[N];} activation;
typedef struct {image *im;size_t handed,waiting,called;argument_set set;} run;
static const argument_set *find_set(run *r,activation *f,size_t i){(void)f;(void)i;return &r->set;}
static cell *argument(run *r,activation *f,const node *s,size_t j){return f->cells+r->im->nodes[s->args[j]].dest;}
static ticket *owner(run *r,activation *f,cell *c,size_t d,const char *what){(void)d;(void)what;if(!c->box || c->index>=N)return NULL;ticket *t=r->im->tickets+c->index;return t->holder==c&&t->activation==f->number?t:NULL;}
static bool fail(run *r,const char *m){(void)r;(void)m;return false;}
static bool argument_fault(run *r,size_t j,const char *m){(void)j;return fail(r,m);}
static const char *a1_cell_full(size_t a,size_t b){(void)a;(void)b;return "full";}
/* EXACT_HELPERS */
static int shared_box=7;static size_t checked=0,failures=0;
static void sample(size_t n,size_t *perm,size_t room){
 image im={0};run r={.im=&im,.called=1};activation first={.number=10,.call=1,.origin=123},next={.number=11,.call=2,.origin=999};cell given[N]={0},pass[N]={0};im.capacity=n;im.nodes[1].arity=n;im.nodes[2].arity=n;
 for(size_t j=0;j<n;j++){given[j]=(cell){&shared_box,j,1};im.tickets[j]=(ticket){&shared_box,&given[j],j+100,9,0,true};im.nodes[2].args[j]=3+j;im.nodes[3+j].dest=perm[j];im.positions[j].ordinal=perm[j]+100;}
 a1_carry(&r,1,given,pass,room);
 for(size_t j=0;j<room;j++){if(j<n){assert(pass[j].index==j&&pass[j].box==&shared_box);assert(a1_receive(&r,&first,j,&pass[j]));assert(im.tickets[j].holder==&first.cells[j]&&im.tickets[j].activation==10&&im.tickets[j].payer==9);}else assert(!pass[j].box);}
 /* Preflight-failure at the last obligation must leave every source and dest untouched. */
 cell old[N];memcpy(old,pass,sizeof old);im.tickets[perm[n-1]].assigned=false;
 assert(!a1_hand(&r,&first,2,pass));assert(memcmp(old,pass,sizeof old)==0);for(size_t j=0;j<n;j++)assert(first.cells[j].box&&im.tickets[j].holder==&first.cells[j]);failures++;
 im.tickets[perm[n-1]].assigned=true;assert(a1_hand(&r,&first,2,pass));assert(r.handed==2&&r.waiting==123);
 for(size_t j=0;j<n;j++){assert(!first.cells[j].box);assert(pass[j].index==perm[j]);assert(im.tickets[perm[j]].holder==&pass[j]);}
 r.called=2;
 for(size_t j=0;j<n;j++){assert(a1_receive(&r,&next,j,&pass[j]));assert(next.cells[j].index==perm[j]);assert(im.tickets[perm[j]].holder==&next.cells[j]);assert(im.tickets[perm[j]].activation==11&&im.tickets[perm[j]].payer==10);}
 assert(next.origin==123&&r.handed==0);checked++;
}
static void permutations(size_t n,size_t k,size_t *p){if(k==n){sample(n,p,n);return;}for(size_t j=k;j<n;j++){size_t t=p[k];p[k]=p[j];p[j]=t;permutations(n,k+1,p);t=p[k];p[k]=p[j];p[j]=t;}}
static uint32_t randstate=542;static uint32_t draw(void){randstate=1664525u*randstate+1013904223u;return randstate;}
int main(void){size_t p[N];for(size_t n=1;n<=5;n++){for(size_t j=0;j<n;j++)p[j]=j;permutations(n,0,p);}size_t exhaustive=checked;for(size_t k=0;k<1000;k++){size_t n=1+draw()%N;for(size_t j=0;j<n;j++)p[j]=j;for(size_t j=n-1;j;j--){size_t a=draw()%(j+1),t=p[j];p[j]=p[a];p[a]=t;}sample(n,p,n+draw()%(N-n+1));}printf("exhaustive=%zu random=%zu preflight_failures_unchanged=%zu\n",exhaustive,checked-exhaustive,failures);}
