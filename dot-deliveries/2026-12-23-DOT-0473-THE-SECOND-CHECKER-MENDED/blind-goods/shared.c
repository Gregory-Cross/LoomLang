#include "a1.h"
ticket loom_a1_tickets[9]={0};
uint64_t loom_a1_visits[8]={0};
cell loom_a1_projection={0};
static const size_t args_3[]={1,2};
static const size_t args_6[]={4,5};
static const size_t args_7[]={3,6};
static const size_t written[]={2,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const size_t first[]={0,1,2,3,4,4,6,7};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"a","d.a",NULL,LOCAL,0,0,3,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"b","d.b","one",LITERAL,0,0,3,2,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"x","d.x",NULL,ADD,0,0,7,1,"d",NULL,2,0,4,args_3,NULL,0,0,0,NULL,NULL},
{"s","d.s",NULL,LOCAL,0,0,6,1,"d",NULL,0,1,5,NULL,NULL,7,0,0,NULL,NULL},
{"s","d.s",NULL,LOCAL,0,0,6,2,"d",NULL,0,1,6,NULL,NULL,7,0,0,NULL,NULL},
{"r","d.r",NULL,ADD,0,0,7,2,"d",NULL,2,0,7,args_6,NULL,0,0,0,NULL,NULL},
{"z","d.z",NULL,LET,0,0,0,0,"d",NULL,2,1,7,args_7,NULL,0,0,0,NULL,NULL},
};
static const image program={"3d2b81148feaebeb403a647e885e9efd6dbe4693de038a9c336bd536f834c310","\141\063\142\055\160\141\151\162","d","d.p",nodes,8,9,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,1,0,3,declared,0,choices,3,spoiled,0,{NULL,NULL},first,NULL,0,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[8]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,3,false)) return M1_INVALID;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_bind(r,&f,7)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_release(r,&f,6,false)) return M1_INVALID;
if(!a1_release(r,&f,5,false)) return M1_INVALID;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_move(r,&f,7)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=8;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source d.z":"empty d.z";
if(i==2) return read?"empty read source t1":"empty t1";
if(i==3) return read?"empty read source t2":"empty t2";
if(i==4) return read?"empty read source t3":"empty t3";
if(i==5) return read?"empty read source t4":"empty t4";
if(i==6) return read?"empty read source t5":"empty t5";
if(i==7) return read?"empty read source t6":"empty t6";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.z";
if(i==2) return "full destination t1";
if(i==3) return "full destination t2";
if(i==4) return "full destination t3";
if(i==5) return "full destination t4";
if(i==6) return "full destination t5";
if(i==7) return "full destination t6";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
} return a1_full(i); }
