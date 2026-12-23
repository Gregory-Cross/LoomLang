#define LOOM_A1 1
#define LOOM_A2 1
#define LOOM_A3 1
#define A1_FILL 0
#define A1_DEPTH 64
#include "a1.h"
ticket loom_a1_tickets[5]={0};
uint64_t loom_a1_visits[4]={0};
cell loom_a1_projection={0};
static const size_t args_2[]={1};
static const size_t args_3[]={2};
static const size_t written[]={0};
static const m1_choice declared[]={{"a","2"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL},
{"n2","d.n2",NULL,LOCAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL},
{"n1","d.n1",NULL,CASE,0,0,3,1,"d",NULL,1,0,2,args_2,NULL,0,3,1,NULL},
{"n0","d.n0",NULL,CASE,0,0,0,0,"d",NULL,1,0,3,args_3,NULL,0,3,0,NULL},
};
static const image program={"841bc9f43267fb986588050444b1db02af554f1c812c25546bdef416909d5100","\141\063\141\055\160\141\151\162","d","d.p",nodes,4,5,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,0,0,3,declared,1,choices,4,spoiled,0,{NULL,NULL},NULL,0,NULL};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[4]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_move(r,&f,3)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=4;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source t1":"empty t1";
if(i==2) return read?"empty read source t2":"empty t2";
if(i==3) return read?"empty read source t3":"empty t3";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination t1";
if(i==2) return "full destination t2";
if(i==3) return "full destination t3";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
} return a1_full(i); }
