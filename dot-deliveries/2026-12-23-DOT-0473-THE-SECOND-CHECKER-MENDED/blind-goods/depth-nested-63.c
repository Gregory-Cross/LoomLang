#include "a1.h"
ticket loom_a1_tickets[508]={0};
uint64_t loom_a1_visits[16]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[127]={0};
producer loom_a1_positions[127]={0};
open_subject loom_a1_subjects[126]={0};
static const char *const formals_1[]={"f.n"};
static const char *const formals_2[]={"g.p"};
static const size_t args_2[]={1};
static const size_t args_5[]={3,4};
static const size_t args_8[]={6,7};
static const size_t args_9[]={8};
static const size_t args_10[]={9};
static const size_t args_12[]={5,10,11};
static const arm arms_12[]={{2,1,"f.inner.b0"}};
static const size_t args_14[]={12,13};
static const size_t written[]={13,4,7,11,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"a","d.a",NULL,LOCAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"r","d.r",NULL,CALL,0,0,0,0,"d","f",1,0,2,args_2,formals_1,0,0,0,NULL,NULL},
{"x","f.x",NULL,LOCAL,0,0,5,1,"f",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"zero","f.zero","zero",LITERAL,0,0,5,2,"f",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"cmp","f.cmp",NULL,COMPARE,0,0,12,1,"f",NULL,2,0,4,args_5,NULL,0,0,0,NULL,NULL},
{"arg","f.arg",NULL,LOCAL,0,0,8,1,"f",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"one","f.one","one",LITERAL,0,0,8,2,"f",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"minus","f.minus",NULL,SUB,0,0,9,1,"f",NULL,2,0,4,args_8,NULL,0,0,0,NULL,NULL},
{"rec","f.rec",NULL,CALL,0,0,10,1,"f","f",1,0,5,args_9,formals_1,0,0,0,NULL,NULL},
{"wrap","f.wrap",NULL,CALL,0,0,12,2,"f","g",1,0,6,args_10,formals_2,0,0,0,NULL,NULL},
{"z","f.z","zero",LITERAL,0,0,12,3,"f",NULL,0,0,6,NULL,NULL,0,0,0,NULL,NULL},
{"inner","f.inner",NULL,ANALYSIS,0,0,14,1,"f",NULL,3,0,6,args_12,NULL,0,1,1,arms_12,NULL},
{"ret","f.ret","zero",LITERAL,0,0,14,2,"f",NULL,0,0,7,NULL,NULL,0,0,0,NULL,NULL},
{"outer","f.outer",NULL,ANALYSIS,0,0,0,0,"f",NULL,2,0,7,args_14,NULL,0,1,0,NULL,NULL},
{"r","g.r",NULL,LOCAL,0,0,0,0,"g",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
};
static const image program={"84faa781561bc5622eb27b1b35a7bf8eac727377269324bd6dd5d9a9282dfa7a","\141\063\142\055\160\141\151\162","d","d.p",nodes,16,508,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,127,127,written,4,0,3,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,loom_a1_subjects,126,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static bool definition_1(run *,activation *,size_t,cell *);
static bool definition_2(run *,activation *,size_t,cell *);
static __attribute__((noinline,unused)) bool definition_2(run *r,activation *caller,size_t call,cell *pass) {
cell frame[2]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
if(!a1_step(r,&f,15)) goto stop;
if(!a1_return(r,&f,1)) goto stop;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=2;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline,unused)) bool definition_1(run *r,activation *caller,size_t call,cell *pass) {
cell frame[8]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
int b;
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
if(!a1_enter(r,&f,14)) goto stop;
if(!a1_enter(r,&f,12)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_release(r,&f,3,false)) return false;
if(!a1_release(r,&f,2,false)) return false;
b=a1_select(r,&f,12); if(b<0) goto stop;
if(b==0) {
if(!a1_open(r,&f,10)) goto stop;
if(!a1_open(r,&f,9)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_step(r,&f,7)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
if(!a1_release(r,&f,3,false)) return false;
if(!a1_release(r,&f,2,false)) return false;
if(!a1_step(r,&f,9)) goto stop;
{ cell pass[2]={frame[4],{NULL,0,0}};
frame[4]=pass[1];
A1_GUARD(stack_call,fill();)
if(!definition_1(r,&f,9,pass)) goto stop; }
if(!a1_step(r,&f,10)) goto stop;
{ cell pass[2]={frame[5],{NULL,0,0}};
frame[5]=pass[1];
A1_GUARD(stack_call,fill();)
if(!definition_2(r,&f,10,pass)) goto stop; }
if(!a1_release(r,&f,1,false)) return false;
} else if(b==1) {
if(!a1_step(r,&f,11)) goto stop;
}
b=a1_select(r,&f,14); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,13)) goto stop;
}
if(!a1_return(r,&f,7)) goto stop;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=8;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[3]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_open(r,&f,2)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
{ cell pass[1]={frame[1]};
frame[1]=(cell){0};
A1_GUARD(stack_call,fill();)
if(!definition_1(r,&f,2,pass)) goto stop; }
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
case 2:
case 9:
if(i==0) return read?"empty read source f.n":"empty f.n";
if(i==1) return read?"empty read source f.inner.b0":"empty f.inner.b0";
if(i==2) return read?"empty read source f.t1":"empty f.t1";
if(i==3) return read?"empty read source f.t2":"empty f.t2";
if(i==4) return read?"empty read source f.t3":"empty f.t3";
if(i==5) return read?"empty read source f.t4":"empty f.t4";
if(i==6) return read?"empty read source f.t5":"empty f.t5";
if(i==7) return read?"empty read source f.t6":"empty f.t6";
break;
case 10:
if(i==0) return read?"empty read source g.p":"empty g.p";
if(i==1) return read?"empty read source g.t1":"empty g.t1";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 2:
case 9:
if(i==0) return "full destination f.n";
if(i==1) return "full destination f.inner.b0";
if(i==2) return "full destination f.t1";
if(i==3) return "full destination f.t2";
if(i==4) return "full destination f.t3";
if(i==5) return "full destination f.t4";
if(i==6) return "full destination f.t5";
if(i==7) return "full destination f.t6";
break;
case 10:
if(i==0) return "full destination g.p";
if(i==1) return "full destination g.t1";
break;
} return a1_full(i); }
