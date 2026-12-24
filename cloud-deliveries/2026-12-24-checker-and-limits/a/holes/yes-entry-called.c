#include "a1.h"
ticket loom_a1_tickets[641]={0};
uint64_t loom_a1_visits[11]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[64]={0};
producer loom_a1_positions[64]={0};
static const char *const formals_0[]={"d.p"};
static const size_t args_3[]={1,2};
static const size_t args_5[]={4};
static const size_t args_6[]={3,5};
static const size_t args_8[]={7};
static const size_t args_9[]={6,8};
static const size_t written[]={10,1,0};
static const m1_choice declared[]={{"b","1"},{"a","2"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"},{"b","1"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const size_t first[]={0,1,1,3,4,5,6,7,8,9,10};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"s-0","d.s-0","v0",LITERAL,0,0,3,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"s-0","d.s-0","v0",LITERAL,0,0,3,2,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2511","d.\303\2511",NULL,COMPARE,0,0,6,1,"d",NULL,2,0,4,args_3,NULL,0,0,0,NULL,NULL},
{"s-3","d.s-3",NULL,LOCAL,0,0,5,1,"d",NULL,0,1,5,NULL,NULL,6,0,0,NULL,NULL},
{"s-4","d.s-4",NULL,LENGTH,0,0,6,2,"d",NULL,1,0,6,args_5,NULL,0,0,0,NULL,NULL},
{"s-2","d.s-2",NULL,LET,0,0,9,1,"d",NULL,2,1,6,args_6,NULL,0,0,0,NULL,NULL},
{"z7","d.z7",NULL,LOCAL,0,0,8,1,"d",NULL,0,0,7,NULL,NULL,0,0,0,NULL,NULL},
{"s-5","d.s-5",NULL,CALL,0,0,9,2,"d","d",1,0,8,args_8,formals_0,0,0,0,NULL,NULL},
{"\303\2516","d.\303\2516",NULL,SUB,0,0,0,0,"d",NULL,2,0,9,args_9,NULL,0,0,0,NULL,NULL},
{"n0","dead.n0","v1",LITERAL,0,0,0,0,"dead",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
};
static const image program={"87b1a87093a523e189cd3bf5af052a20edce83dad82abcfcbb29adc30fa14a1c","\141\063\142\055\160\141\151\162","d","d.p",nodes,11,641,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,64,64,written,2,0,3,declared,2,choices,5,spoiled,0,{NULL,NULL},first,NULL,0,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static bool definition_0(run *,activation *,size_t,cell *);
static bool definition_1(run *,activation *,size_t,cell *);
static __attribute__((noinline,unused)) bool definition_1(run *r,activation *caller,size_t call,cell *pass) {
cell frame[1]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
(void)pass;
a1_close(r,&f);
if(!a1_step(r,&f,10)) goto stop;
if(!a1_return(r,&f,0)) goto stop;
return true;
stop:
if(r->fault) return false;
for(size_t i=1;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline,unused)) bool definition_0(run *r,activation *caller,size_t call,cell *pass) {
cell frame[10]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,3,false)) return false;
if(!a1_release(r,&f,2,false)) return false;
if(!a1_bind(r,&f,6)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_release(r,&f,5,false)) return false;
if(!a1_release(r,&f,1,false)) return false;
if(!a1_open(r,&f,8)) goto stop;
if(!a1_step(r,&f,7)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
{ cell pass[1]={frame[7]};
frame[7]=(cell){0};
A1_GUARD(stack_call,fill();)
if(!definition_0(r,&f,8,pass)) goto stop; }
if(!a1_step(r,&f,9)) goto stop;
if(!a1_release(r,&f,8,false)) return false;
if(!a1_release(r,&f,6,false)) return false;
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
cell frame[10]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,3,false)) return M1_INVALID;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_bind(r,&f,6)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_release(r,&f,5,false)) return M1_INVALID;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_open(r,&f,8)) goto stop;
if(!a1_step(r,&f,7)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
{ cell pass[1]={frame[7]};
frame[7]=(cell){0};
A1_GUARD(stack_call,fill();)
if(!definition_0(r,&f,8,pass)) goto stop; }
if(!a1_step(r,&f,9)) goto stop;
if(!a1_release(r,&f,8,false)) return M1_INVALID;
if(!a1_release(r,&f,6,false)) return M1_INVALID;
if(!a1_move(r,&f,9)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=10;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source d.s-2":"empty d.s-2";
if(i==2) return read?"empty read source t1":"empty t1";
if(i==3) return read?"empty read source t2":"empty t2";
if(i==4) return read?"empty read source t3":"empty t3";
if(i==5) return read?"empty read source t4":"empty t4";
if(i==6) return read?"empty read source t5":"empty t5";
if(i==7) return read?"empty read source t6":"empty t6";
if(i==8) return read?"empty read source t7":"empty t7";
if(i==9) return read?"empty read source t8":"empty t8";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.s-2";
if(i==2) return "full destination t1";
if(i==3) return "full destination t2";
if(i==4) return "full destination t3";
if(i==5) return "full destination t4";
if(i==6) return "full destination t5";
if(i==7) return "full destination t6";
if(i==8) return "full destination t7";
if(i==9) return "full destination t8";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
case 8:
if(i==0) return read?"empty read source d.p":"empty d.p";
if(i==1) return read?"empty read source d.s-2":"empty d.s-2";
if(i==2) return read?"empty read source d.t1":"empty d.t1";
if(i==3) return read?"empty read source d.t2":"empty d.t2";
if(i==4) return read?"empty read source d.t3":"empty d.t3";
if(i==5) return read?"empty read source d.t4":"empty d.t4";
if(i==6) return read?"empty read source d.t5":"empty d.t5";
if(i==7) return read?"empty read source d.t6":"empty d.t6";
if(i==8) return read?"empty read source d.t7":"empty d.t7";
if(i==9) return read?"empty read source d.t8":"empty d.t8";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 8:
if(i==0) return "full destination d.p";
if(i==1) return "full destination d.s-2";
if(i==2) return "full destination d.t1";
if(i==3) return "full destination d.t2";
if(i==4) return "full destination d.t3";
if(i==5) return "full destination d.t4";
if(i==6) return "full destination d.t5";
if(i==7) return "full destination d.t6";
if(i==8) return "full destination d.t7";
if(i==9) return "full destination d.t8";
break;
} return a1_full(i); }
