#include "a1.h"
ticket loom_a1_tickets[7]={0};
uint64_t loom_a1_visits[7]={0};
cell loom_a1_projection={0};
open_subject loom_a1_subjects[1]={0};
static const size_t args_4[]={1,2,3};
static const arm arms_4[]={{1,1,"d.l.b0"}};
static const size_t args_6[]={4,5};
static const size_t written[]={1,3,0};
static const m1_choice declared[]={{"a","2"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"i","d.i","x",LITERAL,0,0,4,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"b","d.b",NULL,LOCAL,0,0,4,2,"d",NULL,0,1,3,NULL,NULL,4,0,0,NULL,NULL},
{"e","d.e","one",LITERAL,0,0,4,3,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"l","d.l",NULL,ANALYSIS,0,0,6,1,"d",NULL,3,0,0,args_4,NULL,0,3,1,arms_4,NULL},
{"q","d.q",NULL,LOCAL,0,0,6,2,"d",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"r","d.r",NULL,TUPLE,0,0,0,0,"d",NULL,2,0,5,args_6,NULL,0,0,0,NULL,NULL},
};
static const image program={"8443274c0051b5f43e34ed3e3e6b56e87f5216aebf74c62a5df496c5abcde378","\141\063\142\055\160\141\151\162","d","d.p",nodes,7,7,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,2,0,3,declared,1,choices,4,spoiled,0,{NULL,NULL},NULL,loom_a1_subjects,1,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[6]={0}; activation f={.cells=frame};
int b;
if(!a1_step(r,&f,0)) goto stop;
if(!a1_enter(r,&f,4)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
b=a1_select(r,&f,4); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,2)) goto stop;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
} else if(b==1) {
if(!a1_step(r,&f,3)) goto stop;
}
if(!a1_step(r,&f,5)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_release(r,&f,4,false)) return M1_INVALID;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_move(r,&f,5)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=6;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source d.l.b0":"empty d.l.b0";
if(i==2) return read?"empty read source t1":"empty t1";
if(i==3) return read?"empty read source t2":"empty t2";
if(i==4) return read?"empty read source t3":"empty t3";
if(i==5) return read?"empty read source t4":"empty t4";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.l.b0";
if(i==2) return "full destination t1";
if(i==3) return "full destination t2";
if(i==4) return "full destination t3";
if(i==5) return "full destination t4";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
} return a1_full(i); }
