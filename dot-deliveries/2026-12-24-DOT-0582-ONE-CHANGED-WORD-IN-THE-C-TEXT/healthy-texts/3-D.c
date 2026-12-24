#include "a1.h"
ticket loom_a1_tickets[10]={0};
uint64_t loom_a1_visits[13]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[2]={0};
producer loom_a1_positions[2]={0};
open_subject loom_a1_subjects[1]={0};
static const char *const formals_1[]={"g.p"};
static const size_t args_2[]={1};
static const size_t args_5[]={3,4};
static const size_t args_10[]={8,9};
static const size_t args_11[]={10};
static const size_t args_12[]={5,6,7,11};
static const arm arms_12[]={{0,1,"g.r.b0"},{1,1,"g.r.b1"},{2,1,"g.r.b2"}};
static const size_t written[]={4,6,9,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"a","d.a",NULL,LOCAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"r","d.r",NULL,CALL,0,0,0,0,"d","g",1,0,2,args_2,formals_1,0,0,0,NULL,NULL},
{"x","g.x",NULL,LOCAL,0,0,5,1,"g",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"z","g.z","zero",LITERAL,0,0,5,2,"g",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"cmp","g.cmp",NULL,COMPARE,0,0,12,1,"g",NULL,2,0,4,args_5,NULL,0,0,0,NULL,NULL},
{"low","g.low","zero",LITERAL,0,0,12,2,"g",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"out","g.out",NULL,LOCAL,0,0,12,3,"g",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"x_copy8","g.x_copy8",NULL,LOCAL,0,0,10,1,"g",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"one","g.one","one",LITERAL,0,0,10,2,"g",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"dec","g.dec",NULL,SUB,0,0,11,1,"g",NULL,2,0,4,args_10,NULL,0,0,0,NULL,NULL},
{"again","g.again",NULL,CALL,0,0,12,4,"g","g",1,0,5,args_11,formals_1,0,0,0,NULL,NULL},
{"r","g.r",NULL,ANALYSIS,0,0,0,0,"g",NULL,4,0,5,args_12,NULL,0,1,3,arms_12,NULL},
};
static const image program={"3fcea1d3ce49af792b53cf276ff95f535386607fdcb391084d5b37172aacc0bd","\141\063\142\055\160\141\151\162","d","d.p",nodes,13,10,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,2,2,written,3,0,3,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,loom_a1_subjects,1,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static bool definition_1(run *,activation *,size_t,cell *);
static __attribute__((noinline,unused)) bool definition_1(run *r,activation *caller,size_t call,cell *pass) {
cell frame[6]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
int b;
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
body:
if(!a1_enter(r,&f,12)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_release(r,&f,3,false)) return false;
if(!a1_release(r,&f,2,false)) return false;
b=a1_select(r,&f,12); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,6)) goto stop;
if(!a1_release(r,&f,1,false)) return false;
} else if(b==1) {
if(!a1_step(r,&f,7)) goto stop;
if(!a1_release(r,&f,1,false)) return false;
} else if(b==2) {
if(!a1_open(r,&f,11)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
if(!a1_step(r,&f,9)) goto stop;
if(!a1_step(r,&f,10)) goto stop;
if(!a1_release(r,&f,3,false)) return false;
if(!a1_release(r,&f,2,false)) return false;
if(!a1_tail(r,&f,11)) goto stop;
if(!a1_release(r,&f,1,false)) return false;
if(!a1_release(r,&f,0,false)) return false;
if(!a1_jump(r,&f,11)) goto stop;
goto body;
}
if(!a1_return(r,&f,5)) goto stop;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=6;i-->0;) if(!a1_release(r,&f,i,true)) return false;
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
case 11:
if(i==0) return read?"empty read source g.p":"empty g.p";
if(i==1) return read?"empty read source g.cell.1":"empty g.cell.1";
if(i==2) return read?"empty read source g.t1":"empty g.t1";
if(i==3) return read?"empty read source g.t2":"empty g.t2";
if(i==4) return read?"empty read source g.t3":"empty g.t3";
if(i==5) return read?"empty read source g.t4":"empty g.t4";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 2:
case 11:
if(i==0) return "full destination g.p";
if(i==1) return "full destination g.cell.1";
if(i==2) return "full destination g.t1";
if(i==3) return "full destination g.t2";
if(i==4) return "full destination g.t3";
if(i==5) return "full destination g.t4";
break;
} return a1_full(i); }
