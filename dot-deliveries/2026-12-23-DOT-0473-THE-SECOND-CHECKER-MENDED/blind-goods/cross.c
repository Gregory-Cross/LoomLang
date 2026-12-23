#include "a1.h"
ticket loom_a1_tickets[12]={0};
uint64_t loom_a1_visits[12]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[2]={0};
producer loom_a1_positions[4]={0};
open_subject loom_a1_subjects[1]={0};
static const char *const formals_1[]={"f.x","f.y"};
static const size_t args_3[]={1,2};
static const size_t args_6[]={4,5};
static const size_t args_9[]={7,8};
static const size_t args_11[]={6,9,10};
static const arm arms_11[]={{2,2,"f.r.b0"}};
static const size_t written[]={2,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"a","d.a",NULL,LOCAL,0,0,3,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"b","d.b","one",LITERAL,0,0,3,2,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"r","d.r",NULL,CALL,0,0,0,0,"d","f",2,0,3,args_3,formals_1,0,0,0,NULL,NULL},
{"a","f.a",NULL,LOCAL,0,0,6,1,"f",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"b","f.b",NULL,LOCAL,0,0,6,2,"f",NULL,0,1,4,NULL,NULL,0,0,0,NULL,NULL},
{"cmp","f.cmp",NULL,COMPARE,0,0,11,1,"f",NULL,2,0,5,args_6,NULL,0,0,0,NULL,NULL},
{"m","f.m",NULL,LOCAL,0,0,9,1,"f",NULL,0,1,3,NULL,NULL,0,0,0,NULL,NULL},
{"n","f.n",NULL,LOCAL,0,0,9,2,"f",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"again","f.again",NULL,CALL,0,0,11,2,"f","f",2,0,6,args_9,formals_1,0,0,0,NULL,NULL},
{"end","f.end",NULL,LOCAL,0,0,11,3,"f",NULL,0,0,6,NULL,NULL,0,0,0,NULL,NULL},
{"r","f.r",NULL,ANALYSIS,0,0,0,0,"f",NULL,3,0,6,args_11,NULL,0,1,1,arms_11,NULL},
};
static const image program={"016b6d596b1b16591065e663d239ea4bec174e937cd4c5cfa996dd40b5980286","\141\063\142\055\160\141\151\162","d","d.p",nodes,12,12,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,2,4,written,1,0,3,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,loom_a1_subjects,1,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static bool definition_1(run *,activation *,size_t,cell *);
static __attribute__((noinline,unused)) bool definition_1(run *r,activation *caller,size_t call,cell *pass) {
cell frame[7]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
int b;
if(!a1_receive(r,&f,0,pass+0)) return false;
if(!a1_receive(r,&f,1,pass+1)) return false;
a1_close(r,&f);
body:
if(!a1_enter(r,&f,11)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_release(r,&f,4,false)) return false;
if(!a1_release(r,&f,3,false)) return false;
b=a1_select(r,&f,11); if(b<0) goto stop;
if(b==0) {
if(!a1_open(r,&f,9)) goto stop;
if(!a1_step(r,&f,7)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
if(!a1_tail(r,&f,9)) goto stop;
if(!a1_release(r,&f,2,false)) return false;
if(!a1_release(r,&f,1,false)) return false;
if(!a1_release(r,&f,0,false)) return false;
if(!a1_jump(r,&f,9)) goto stop;
goto body;
} else if(b==1) {
if(!a1_step(r,&f,10)) goto stop;
}
if(!a1_return(r,&f,6)) goto stop;
if(!a1_release(r,&f,1,false)) return false;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=7;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[4]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_open(r,&f,3)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
{ cell pass[2]={frame[1],frame[2]};
frame[1]=(cell){0};
frame[2]=(cell){0};
A1_GUARD(stack_call,fill();)
if(!definition_1(r,&f,3,pass)) goto stop; }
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
case 3:
case 9:
if(i==0) return read?"empty read source f.x":"empty f.x";
if(i==1) return read?"empty read source f.y":"empty f.y";
if(i==2) return read?"empty read source f.r.b0":"empty f.r.b0";
if(i==3) return read?"empty read source f.t1":"empty f.t1";
if(i==4) return read?"empty read source f.t2":"empty f.t2";
if(i==5) return read?"empty read source f.t3":"empty f.t3";
if(i==6) return read?"empty read source f.t4":"empty f.t4";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 3:
case 9:
if(i==0) return "full destination f.x";
if(i==1) return "full destination f.y";
if(i==2) return "full destination f.r.b0";
if(i==3) return "full destination f.t1";
if(i==4) return "full destination f.t2";
if(i==5) return "full destination f.t3";
if(i==6) return "full destination f.t4";
break;
} return a1_full(i); }
