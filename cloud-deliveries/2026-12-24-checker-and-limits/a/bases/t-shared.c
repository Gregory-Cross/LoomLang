#include "a1.h"
ticket loom_a1_tickets[640]={0};
uint64_t loom_a1_visits[24]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[64]={0};
producer loom_a1_positions[64]={0};
open_subject loom_a1_subjects[63]={0};
static const char *const formals_1[]={"f.p"};
static const size_t args_4[]={2,3};
static const size_t args_5[]={1,4};
static const size_t args_7[]={6};
static const size_t args_8[]={5,7};
static const size_t args_11[]={9,10};
static const size_t args_14[]={12,13};
static const size_t args_17[]={15,16};
static const size_t args_18[]={17};
static const size_t args_19[]={14,18};
static const size_t args_22[]={20,21};
static const size_t args_23[]={11,19,22};
static const arm arms_23[]={{2,1,"f.\303\2513.b0"}};
static const size_t written[]={3,1,6,12,10,16,0};
static const m1_choice declared[]={{"b","1"},{"a","2"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"},{"b","1"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const size_t first[]={0,1,2,3,4,5,6,7,8,9,10,11,12,12,14,15,16,17,18,19,20,21,22,23};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"n4","d.n4","e",LITERAL,0,0,5,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"s-5","d.s-5",NULL,LOCAL,0,0,4,1,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"n7","d.n7","v2",LITERAL,0,0,4,2,"d",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2516","d.\303\2516",NULL,LET,0,0,5,2,"d",NULL,2,1,4,args_4,NULL,0,0,0,NULL,NULL},
{"n8","d.n8",NULL,ADD,0,0,8,1,"d",NULL,2,0,5,args_5,NULL,0,0,0,NULL,NULL},
{"s-9","d.s-9","v2",LITERAL,0,0,7,1,"d",NULL,0,0,6,NULL,NULL,0,0,0,NULL,NULL},
{"\303\25110","d.\303\25110",NULL,CALL,0,0,8,2,"d","f",1,0,7,args_7,formals_1,0,0,0,NULL,NULL},
{"n11","d.n11",NULL,GET,0,0,0,0,"d",NULL,2,0,8,args_8,NULL,0,0,0,NULL,NULL},
{"s-0","f.s-0",NULL,LOCAL,0,0,11,1,"f",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"n1","f.n1","v0",LITERAL,0,0,11,2,"f",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"n2","f.n2",NULL,COMPARE,0,0,23,1,"f",NULL,2,0,4,args_11,NULL,0,0,0,NULL,NULL},
{"s-8","f.s-8","v7",LITERAL,0,0,14,1,"f",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"s-8","f.s-8","v7",LITERAL,0,0,14,2,"f",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"s-9","f.s-9",NULL,SUB,0,0,19,1,"f",NULL,2,0,4,args_14,NULL,0,0,0,NULL,NULL},
{"n4","f.n4",NULL,LOCAL,0,0,17,1,"f",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"n5","f.n5","v1",LITERAL,0,0,17,2,"f",NULL,0,0,6,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2516","f.\303\2516",NULL,SUB,0,0,18,1,"f",NULL,2,0,7,args_17,NULL,0,0,0,NULL,NULL},
{"s-7","f.s-7",NULL,CALL,0,0,19,2,"f","f",1,0,8,args_18,formals_1,0,0,0,NULL,NULL},
{"\303\25110","f.\303\25110",NULL,TUPLE,0,0,23,2,"f",NULL,2,0,9,args_19,NULL,0,0,0,NULL,NULL},
{"n11","f.n11",NULL,LOCAL,0,0,22,1,"f",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"n13","f.n13",NULL,LOCAL,0,0,22,2,"f",NULL,0,0,9,NULL,NULL,0,0,0,NULL,NULL},
{"\303\25112","f.\303\25112",NULL,ANALYSIS,0,0,23,3,"f",NULL,2,0,9,args_22,NULL,0,3,0,NULL,NULL},
{"\303\2513","f.\303\2513",NULL,ANALYSIS,0,0,0,0,"f",NULL,3,0,9,args_23,NULL,0,1,1,arms_23,NULL},
};
static const image program={"5c67e62d860348e276ac6084fff53dd381fc16797714e32c5fc4f2e4c7a56293","\141\063\142\055\160\141\151\162","d","d.p",nodes,24,640,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,64,64,written,6,0,3,declared,2,choices,5,spoiled,0,{NULL,NULL},first,loom_a1_subjects,63,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static bool definition_1(run *,activation *,size_t,cell *);
static __attribute__((noinline,unused)) bool definition_1(run *r,activation *caller,size_t call,cell *pass) {
cell frame[10]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
int b;
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
if(!a1_enter(r,&f,23)) goto stop;
if(!a1_step(r,&f,9)) goto stop;
if(!a1_step(r,&f,10)) goto stop;
if(!a1_step(r,&f,11)) goto stop;
if(!a1_release(r,&f,3,false)) return false;
if(!a1_release(r,&f,2,false)) return false;
b=a1_select(r,&f,23); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,12)) goto stop;
if(!a1_step(r,&f,13)) goto stop;
if(!a1_step(r,&f,14)) goto stop;
if(!a1_release(r,&f,3,false)) return false;
if(!a1_release(r,&f,2,false)) return false;
if(!a1_open(r,&f,18)) goto stop;
if(!a1_step(r,&f,15)) goto stop;
if(!a1_step(r,&f,16)) goto stop;
if(!a1_step(r,&f,17)) goto stop;
if(!a1_release(r,&f,6,false)) return false;
if(!a1_release(r,&f,5,false)) return false;
if(!a1_step(r,&f,18)) goto stop;
{ cell pass[2]={frame[7],{NULL,0,0}};
frame[7]=pass[1];
A1_GUARD(stack_call,fill();)
if(!definition_1(r,&f,18,pass)) goto stop; }
if(!a1_step(r,&f,19)) goto stop;
if(!a1_release(r,&f,8,false)) return false;
if(!a1_release(r,&f,4,false)) return false;
if(!a1_release(r,&f,1,false)) return false;
} else if(b==1) {
if(!a1_enter(r,&f,22)) goto stop;
if(!a1_step(r,&f,20)) goto stop;
b=a1_select(r,&f,22); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,21)) goto stop;
}
}
if(!a1_return(r,&f,9)) goto stop;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=10;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[9]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_bind(r,&f,4)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_release(r,&f,4,false)) return M1_INVALID;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_open(r,&f,7)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_step(r,&f,7)) goto stop;
{ cell pass[1]={frame[6]};
frame[6]=(cell){0};
A1_GUARD(stack_call,fill();)
if(!definition_1(r,&f,7,pass)) goto stop; }
if(!a1_step(r,&f,8)) goto stop;
if(!a1_release(r,&f,7,false)) return M1_INVALID;
if(!a1_release(r,&f,5,false)) return M1_INVALID;
if(!a1_move(r,&f,8)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=9;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source d.\303\2516":"empty d.\303\2516";
if(i==2) return read?"empty read source t1":"empty t1";
if(i==3) return read?"empty read source t2":"empty t2";
if(i==4) return read?"empty read source t3":"empty t3";
if(i==5) return read?"empty read source t4":"empty t4";
if(i==6) return read?"empty read source t5":"empty t5";
if(i==7) return read?"empty read source t6":"empty t6";
if(i==8) return read?"empty read source t7":"empty t7";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.\303\2516";
if(i==2) return "full destination t1";
if(i==3) return "full destination t2";
if(i==4) return "full destination t3";
if(i==5) return "full destination t4";
if(i==6) return "full destination t5";
if(i==7) return "full destination t6";
if(i==8) return "full destination t7";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
case 7:
case 18:
if(i==0) return read?"empty read source f.p":"empty f.p";
if(i==1) return read?"empty read source f.\303\2513.b0":"empty f.\303\2513.b0";
if(i==2) return read?"empty read source f.t1":"empty f.t1";
if(i==3) return read?"empty read source f.t2":"empty f.t2";
if(i==4) return read?"empty read source f.t3":"empty f.t3";
if(i==5) return read?"empty read source f.t4":"empty f.t4";
if(i==6) return read?"empty read source f.t5":"empty f.t5";
if(i==7) return read?"empty read source f.t6":"empty f.t6";
if(i==8) return read?"empty read source f.t7":"empty f.t7";
if(i==9) return read?"empty read source f.t8":"empty f.t8";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 7:
case 18:
if(i==0) return "full destination f.p";
if(i==1) return "full destination f.\303\2513.b0";
if(i==2) return "full destination f.t1";
if(i==3) return "full destination f.t2";
if(i==4) return "full destination f.t3";
if(i==5) return "full destination f.t4";
if(i==6) return "full destination f.t5";
if(i==7) return "full destination f.t6";
if(i==8) return "full destination f.t7";
if(i==9) return "full destination f.t8";
break;
} return a1_full(i); }
