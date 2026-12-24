#include "a1.h"
ticket loom_a1_tickets[14]={0};
uint64_t loom_a1_visits[24]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[2]={0};
producer loom_a1_positions[2]={0};
open_subject loom_a1_subjects[1]={0};
static const char *const formals_1[]={"f.p"};
static const size_t args_2[]={1};
static const size_t args_5[]={3,4};
static const size_t args_8[]={6,7};
static const size_t args_12[]={9,10,11};
static const arm arms_12[]={{1,3,"f.\303\25117.b0"},{0,3,"f.\303\25117.b1"}};
static const size_t args_15[]={13,14};
static const size_t args_18[]={16,17};
static const size_t args_19[]={18};
static const size_t args_20[]={15,19};
static const size_t args_21[]={8,12,20};
static const arm arms_21[]={{1,2,"f.\303\25115.b0"}};
static const size_t args_23[]={5,21,22};
static const arm arms_23[]={{2,1,"f.s-3.b0"}};
static const size_t written[]={1,22,13,17,7,4,9,0};
static const m1_choice declared[]={{"b","1"},{"a","2"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"},{"b","1"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2510","d.\303\2510","v7",LITERAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"n1","d.n1",NULL,CALL,0,0,0,0,"d","f",1,0,2,args_2,formals_1,0,0,0,NULL,NULL},
{"\303\2510","f.\303\2510",NULL,LOCAL,0,0,5,1,"f",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"n1","f.n1","v0",LITERAL,0,0,5,2,"f",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2512","f.\303\2512",NULL,COMPARE,0,0,23,1,"f",NULL,2,0,6,args_5,NULL,0,0,0,NULL,NULL},
{"n12","f.n12",NULL,LOCAL,0,0,8,1,"f",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"s-13","f.s-13","v2",LITERAL,0,0,8,2,"f",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"\303\25114","f.\303\25114",NULL,COMPARE,0,0,21,1,"f",NULL,2,0,6,args_8,NULL,0,0,0,NULL,NULL},
{"s-16","f.s-16","v2",LITERAL,0,0,12,1,"f",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"n18","f.n18",NULL,LOCAL,0,0,12,2,"f",NULL,0,0,9,NULL,NULL,0,0,0,NULL,NULL},
{"s-19","f.s-19",NULL,LOCAL,0,0,12,3,"f",NULL,0,0,9,NULL,NULL,0,0,0,NULL,NULL},
{"\303\25117","f.\303\25117",NULL,ANALYSIS,0,0,21,2,"f",NULL,3,0,9,args_12,NULL,0,2,2,arms_12,NULL},
{"n8","f.n8","t",LITERAL,0,0,15,1,"f",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"s-10","f.s-10",NULL,LOCAL,0,0,15,2,"f",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"n9","f.n9",NULL,ANALYSIS,0,0,20,1,"f",NULL,2,0,5,args_15,NULL,0,2,0,NULL,NULL},
{"s-4","f.s-4",NULL,LOCAL,0,0,18,1,"f",NULL,0,0,6,NULL,NULL,0,0,0,NULL,NULL},
{"n5","f.n5","v1",LITERAL,0,0,18,2,"f",NULL,0,0,7,NULL,NULL,0,0,0,NULL,NULL},
{"s-6","f.s-6",NULL,SUB,0,0,19,1,"f",NULL,2,0,8,args_18,NULL,0,0,0,NULL,NULL},
{"\303\2517","f.\303\2517",NULL,CALL,0,0,20,2,"f","f",1,0,9,args_19,formals_1,0,0,0,NULL,NULL},
{"s-11","f.s-11",NULL,LET,0,0,21,3,"f",NULL,2,2,9,args_20,NULL,0,0,0,NULL,NULL},
{"\303\25115","f.\303\25115",NULL,ANALYSIS,0,0,23,2,"f",NULL,3,0,9,args_21,NULL,0,1,1,arms_21,NULL},
{"n20","f.n20","e",LITERAL,0,0,23,3,"f",NULL,0,0,9,NULL,NULL,0,0,0,NULL,NULL},
{"s-3","f.s-3",NULL,ANALYSIS,0,0,0,0,"f",NULL,3,0,9,args_23,NULL,0,1,1,arms_23,NULL},
};
static const image program={"e01ab4189abf1a182bdc4b1f39a32c94576cd3e002b55246123ba78cc0d9a3c5","\141\063\142\055\160\141\151\162","d","d.p",nodes,24,14,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,2,2,written,7,0,3,declared,2,choices,5,spoiled,0,{NULL,NULL},NULL,loom_a1_subjects,1,NULL,NULL,0};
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
body:
if(!a1_enter(r,&f,23)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_release(r,&f,5,false)) return false;
if(!a1_release(r,&f,4,false)) return false;
b=a1_select(r,&f,23); if(b<0) goto stop;
if(b==0) {
if(!a1_enter(r,&f,21)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_step(r,&f,7)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
if(!a1_release(r,&f,5,false)) return false;
if(!a1_release(r,&f,4,false)) return false;
b=a1_select(r,&f,21); if(b<0) goto stop;
if(b==0) {
if(!a1_enter(r,&f,12)) goto stop;
if(!a1_step(r,&f,9)) goto stop;
b=a1_select(r,&f,12); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,10)) goto stop;
if(!a1_release(r,&f,3,false)) return false;
} else if(b==1) {
if(!a1_step(r,&f,11)) goto stop;
if(!a1_release(r,&f,3,false)) return false;
}
if(!a1_release(r,&f,2,false)) return false;
} else if(b==1) {
if(!a1_enter(r,&f,15)) goto stop;
if(!a1_step(r,&f,13)) goto stop;
b=a1_select(r,&f,15); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,14)) goto stop;
}
if(!a1_bind(r,&f,20)) goto stop;
if(!a1_open(r,&f,19)) goto stop;
if(!a1_step(r,&f,16)) goto stop;
if(!a1_step(r,&f,17)) goto stop;
if(!a1_step(r,&f,18)) goto stop;
if(!a1_release(r,&f,7,false)) return false;
if(!a1_release(r,&f,6,false)) return false;
if(!a1_tail(r,&f,19)) goto stop;
if(!a1_release(r,&f,2,false)) return false;
if(!a1_release(r,&f,1,false)) return false;
if(!a1_release(r,&f,0,false)) return false;
if(!a1_jump(r,&f,19)) goto stop;
goto body;
}
if(!a1_release(r,&f,1,false)) return false;
} else if(b==1) {
if(!a1_step(r,&f,22)) goto stop;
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
case 19:
if(i==0) return read?"empty read source f.p":"empty f.p";
if(i==1) return read?"empty read source f.s-3.b0":"empty f.s-3.b0";
if(i==2) return read?"empty read source f.cell.2":"empty f.cell.2";
if(i==3) return read?"empty read source f.cell.3":"empty f.cell.3";
if(i==4) return read?"empty read source f.t1":"empty f.t1";
if(i==5) return read?"empty read source f.t2":"empty f.t2";
if(i==6) return read?"empty read source f.t3":"empty f.t3";
if(i==7) return read?"empty read source f.t4":"empty f.t4";
if(i==8) return read?"empty read source f.t5":"empty f.t5";
if(i==9) return read?"empty read source f.t6":"empty f.t6";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 2:
case 19:
if(i==0) return "full destination f.p";
if(i==1) return "full destination f.s-3.b0";
if(i==2) return "full destination f.cell.2";
if(i==3) return "full destination f.cell.3";
if(i==4) return "full destination f.t1";
if(i==5) return "full destination f.t2";
if(i==6) return "full destination f.t3";
if(i==7) return "full destination f.t4";
if(i==8) return "full destination f.t5";
if(i==9) return "full destination f.t6";
break;
} return a1_full(i); }
