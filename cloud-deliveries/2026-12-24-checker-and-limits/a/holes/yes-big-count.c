#include "a1.h"
ticket loom_a1_tickets[4]={0};
uint64_t loom_a1_visits[3]={0};
cell loom_a1_projection={0};
static const size_t args_2[]={1};
static const size_t written[]={0};
static const m1_choice declared[]={{"big","1000000000000000000000000000000"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"big","1000000000000000000000000000000"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"a","d.a",NULL,LOCAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"r","d.r",NULL,CASE,0,0,0,0,"d",NULL,1,0,2,args_2,NULL,0,3,18446744073709551615u,NULL,NULL},
};
static const image program={"db0fa7e1e6ff5b9319766d7513886e01b0e12c4a61e10c1d733cdb98d05fd011","\141\063\142\055\160\141\151\162","d","d.p",nodes,3,4,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,0,0,3,declared,1,choices,4,spoiled,0,{NULL,NULL},NULL,NULL,0,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[3]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_move(r,&f,2)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=3;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source t1":"empty t1";
if(i==2) return read?"empty read source t2":"empty t2";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination t1";
if(i==2) return "full destination t2";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
} return a1_full(i); }
