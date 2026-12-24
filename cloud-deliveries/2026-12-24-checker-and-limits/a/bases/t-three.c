#include "a1.h"
ticket loom_a1_tickets[16]={0};
uint64_t loom_a1_visits[19]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[1]={0};
producer loom_a1_positions[2]={0};
static const char *const formals_2[]={"f.p","f.q"};
static const size_t args_3[]={1,2};
static const size_t args_6[]={4,5};
static const size_t args_9[]={7,8};
static const size_t args_10[]={6,9};
static const size_t args_11[]={3,10};
static const size_t args_15[]={14};
static const size_t args_17[]={16};
static const size_t args_18[]={15,17};
static const size_t written[]={12,7,8,2,1,4,0};
static const m1_choice declared[]={{"b","1"},{"a","2"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"},{"b","1"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"s-0","d.s-0","v7",LITERAL,0,0,3,1,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"s-1","d.s-1","none",LITERAL,0,0,3,2,"d",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"s-2","d.s-2",NULL,CALL,0,0,11,1,"d","f",2,0,5,args_3,formals_2,0,0,0,NULL,NULL},
{"n4","d.n4","e",LITERAL,0,0,6,1,"d",NULL,0,0,6,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2515","d.\303\2515",NULL,LOCAL,0,0,6,2,"d",NULL,0,1,7,NULL,NULL,11,0,0,NULL,NULL},
{"\303\2516","d.\303\2516",NULL,SUB,0,0,10,1,"d",NULL,2,0,8,args_6,NULL,0,0,0,NULL,NULL},
{"\303\2517","d.\303\2517","e",LITERAL,0,0,9,1,"d",NULL,0,0,9,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2519","d.\303\2519","v1",LITERAL,0,0,9,2,"d",NULL,0,0,10,NULL,NULL,0,0,0,NULL,NULL},
{"s-8","d.s-8",NULL,LET,0,0,10,2,"d",NULL,2,2,10,args_9,NULL,0,0,0,NULL,NULL},
{"\303\25110","d.\303\25110",NULL,GET,0,0,11,2,"d",NULL,2,0,11,args_10,NULL,0,0,0,NULL,NULL},
{"\303\2513","d.\303\2513",NULL,LET,0,0,0,0,"d",NULL,2,1,11,args_11,NULL,0,0,0,NULL,NULL},
{"n0","dead.n0","v1",LITERAL,0,0,0,0,"dead",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"n0","f.n0",NULL,LOCAL,0,0,0,0,"f",NULL,0,1,2,NULL,NULL,0,0,0,NULL,NULL},
{"n0","g.n0",NULL,LOCAL,0,0,15,1,"g",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2511","g.\303\2511",NULL,LENGTH,0,0,18,1,"g",NULL,1,0,3,args_15,NULL,0,0,0,NULL,NULL},
{"n2","g.n2",NULL,LOCAL,0,0,17,1,"g",NULL,0,1,4,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2513","g.\303\2513",NULL,LENGTH,0,0,18,2,"g",NULL,1,0,5,args_17,NULL,0,0,0,NULL,NULL},
{"\303\2514","g.\303\2514",NULL,COMPARE,0,0,0,0,"g",NULL,2,0,6,args_18,NULL,0,0,0,NULL,NULL},
};
static const image program={"015df395cecdcf383025a2969669172fdc25c45bc943b8af58d1425295edc5d5","\141\063\142\055\160\141\151\162","d","d.p",nodes,19,16,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,1,2,written,6,0,3,declared,2,choices,5,spoiled,0,{NULL,NULL},NULL,NULL,0,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static bool definition_1(run *,activation *,size_t,cell *);
static bool definition_2(run *,activation *,size_t,cell *);
static bool definition_3(run *,activation *,size_t,cell *);
static __attribute__((noinline,unused)) bool definition_3(run *r,activation *caller,size_t call,cell *pass) {
cell frame[7]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
if(!a1_receive(r,&f,1,pass+1)) return false;
a1_close(r,&f);
if(!a1_step(r,&f,14)) goto stop;
if(!a1_step(r,&f,15)) goto stop;
if(!a1_release(r,&f,2,false)) return false;
if(!a1_step(r,&f,16)) goto stop;
if(!a1_step(r,&f,17)) goto stop;
if(!a1_release(r,&f,4,false)) return false;
if(!a1_step(r,&f,18)) goto stop;
if(!a1_release(r,&f,5,false)) return false;
if(!a1_release(r,&f,3,false)) return false;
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
static __attribute__((noinline,unused)) bool definition_2(run *r,activation *caller,size_t call,cell *pass) {
cell frame[3]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
if(!a1_receive(r,&f,1,pass+1)) return false;
a1_close(r,&f);
if(!a1_step(r,&f,13)) goto stop;
if(!a1_return(r,&f,2)) goto stop;
if(!a1_release(r,&f,1,false)) return false;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=3;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[12]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_open(r,&f,3)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
{ cell pass[2]={frame[3],frame[4]};
frame[3]=(cell){0};
frame[4]=(cell){0};
A1_GUARD(stack_call,fill();)
if(!definition_2(r,&f,3,pass)) goto stop; }
if(!a1_bind(r,&f,11)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_release(r,&f,7,false)) return M1_INVALID;
if(!a1_release(r,&f,6,false)) return M1_INVALID;
if(!a1_step(r,&f,7)) goto stop;
if(!a1_bind(r,&f,9)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_step(r,&f,10)) goto stop;
if(!a1_release(r,&f,10,false)) return M1_INVALID;
if(!a1_release(r,&f,8,false)) return M1_INVALID;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_move(r,&f,11)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=12;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
static __attribute__((noinline,unused)) bool definition_1(run *r,activation *caller,size_t call,cell *pass) {
cell frame[1]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
(void)pass;
a1_close(r,&f);
if(!a1_step(r,&f,12)) goto stop;
if(!a1_return(r,&f,0)) goto stop;
return true;
stop:
if(r->fault) return false;
for(size_t i=1;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source d.\303\2513":"empty d.\303\2513";
if(i==2) return read?"empty read source d.s-8":"empty d.s-8";
if(i==3) return read?"empty read source t1":"empty t1";
if(i==4) return read?"empty read source t2":"empty t2";
if(i==5) return read?"empty read source t3":"empty t3";
if(i==6) return read?"empty read source t4":"empty t4";
if(i==7) return read?"empty read source t5":"empty t5";
if(i==8) return read?"empty read source t6":"empty t6";
if(i==9) return read?"empty read source t7":"empty t7";
if(i==10) return read?"empty read source t8":"empty t8";
if(i==11) return read?"empty read source t9":"empty t9";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.\303\2513";
if(i==2) return "full destination d.s-8";
if(i==3) return "full destination t1";
if(i==4) return "full destination t2";
if(i==5) return "full destination t3";
if(i==6) return "full destination t4";
if(i==7) return "full destination t5";
if(i==8) return "full destination t6";
if(i==9) return "full destination t7";
if(i==10) return "full destination t8";
if(i==11) return "full destination t9";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
case 3:
if(i==0) return read?"empty read source f.p":"empty f.p";
if(i==1) return read?"empty read source f.q":"empty f.q";
if(i==2) return read?"empty read source f.t1":"empty f.t1";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 3:
if(i==0) return "full destination f.p";
if(i==1) return "full destination f.q";
if(i==2) return "full destination f.t1";
break;
} return a1_full(i); }
