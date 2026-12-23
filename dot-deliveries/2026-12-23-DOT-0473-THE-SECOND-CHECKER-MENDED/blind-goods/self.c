#include "a1.h"
ticket loom_a1_tickets[7]={0};
uint64_t loom_a1_visits[8]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[1]={0};
producer loom_a1_positions[1]={0};
open_subject loom_a1_subjects[1]={0};
static const char *const formals_0[]={"d.p"};
static const size_t args_3[]={1,2};
static const size_t args_5[]={4};
static const size_t args_7[]={3,5,6};
static const arm arms_7[]={{2,1,"d.r.b0"}};
static const size_t written[]={2,4,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"x","d.x",NULL,LOCAL,0,0,3,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"zero","d.zero","zero",LITERAL,0,0,3,2,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"cmp","d.cmp",NULL,COMPARE,0,0,7,1,"d",NULL,2,0,4,args_3,NULL,0,0,0,NULL,NULL},
{"k","d.k","zero",LITERAL,0,0,5,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"again","d.again",NULL,CALL,0,0,7,2,"d","d",1,0,5,args_5,formals_0,0,0,0,NULL,NULL},
{"z","d.z",NULL,LOCAL,0,0,7,3,"d",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"r","d.r",NULL,ANALYSIS,0,0,0,0,"d",NULL,3,0,5,args_7,NULL,0,1,1,arms_7,NULL},
};
static const image program={"6a9fd26055fd52e406e483b2770e2d8740c18898566f765a10112d116b5fb168","\141\063\142\055\160\141\151\162","d","d.p",nodes,8,7,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,1,1,written,2,0,3,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,loom_a1_subjects,1,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[6]={0}; activation f={.cells=frame};
int b;
if(!a1_step(r,&f,0)) goto stop;
body:
if(!a1_enter(r,&f,7)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,3,false)) return M1_INVALID;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
b=a1_select(r,&f,7); if(b<0) goto stop;
if(b==0) {
if(!a1_open(r,&f,5)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_tail(r,&f,5)) goto stop;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_jump(r,&f,5)) goto stop;
goto body;
} else if(b==1) {
if(!a1_step(r,&f,6)) goto stop;
}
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
if(i==1) return read?"empty read source d.r.b0":"empty d.r.b0";
if(i==2) return read?"empty read source t1":"empty t1";
if(i==3) return read?"empty read source t2":"empty t2";
if(i==4) return read?"empty read source t3":"empty t3";
if(i==5) return read?"empty read source t4":"empty t4";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.r.b0";
if(i==2) return "full destination t1";
if(i==3) return "full destination t2";
if(i==4) return "full destination t3";
if(i==5) return "full destination t4";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
case 5:
if(i==0) return read?"empty read source d.p":"empty d.p";
if(i==1) return read?"empty read source d.r.b0":"empty d.r.b0";
if(i==2) return read?"empty read source d.t1":"empty d.t1";
if(i==3) return read?"empty read source d.t2":"empty d.t2";
if(i==4) return read?"empty read source d.t3":"empty d.t3";
if(i==5) return read?"empty read source d.t4":"empty d.t4";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 5:
if(i==0) return "full destination d.p";
if(i==1) return "full destination d.r.b0";
if(i==2) return "full destination d.t1";
if(i==3) return "full destination d.t2";
if(i==4) return "full destination d.t3";
if(i==5) return "full destination d.t4";
break;
} return a1_full(i); }
