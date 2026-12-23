#include "a1.h"
ticket loom_a1_tickets[8]={0};
uint64_t loom_a1_visits[7]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[1]={0};
producer loom_a1_positions[1]={0};
static const char *const formals_1[]={"f.n"};
static const size_t args_2[]={1};
static const size_t args_3[]={2};
static const size_t args_6[]={4,5};
static const struct case_tag tags_6[]={{3,0},{0,0}};
static const pattern heads_6[]={{tags_6+0,1,1,"f.r0.x"},{tags_6+1,0,1,"f.r1.x"},{tags_6+1,0,0,NULL}};
static const size_t written[]={4,5,0};
static const m1_choice declared[]={{"tag","2"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"tag","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const size_t ruled[]={6};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"arg","d.arg",NULL,LOCAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"a","d.a",NULL,CASE,0,0,3,1,"d",NULL,1,0,2,args_2,NULL,0,3,1,NULL,NULL},
{"r","d.r",NULL,CALL,0,0,0,0,"d","f",1,0,3,args_3,formals_1,0,0,0,NULL,NULL},
{"z","f.z","zero",LITERAL,0,0,6,1,"f",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"v","f.v","one",LITERAL,0,0,6,2,"f",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"rules.","f.rules.",NULL,RULES,0,0,0,0,"f",NULL,2,0,2,args_6,NULL,0,1,2,NULL,heads_6},
};
static const image program={"caf41a20223d403a7b0c41a905d30667fa26b5feeb5c463bf3a21e93ca8e8b6b","\141\063\142\055\160\141\151\162","d","d.p",nodes,7,8,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,1,1,written,2,0,3,declared,1,choices,4,spoiled,0,{NULL,NULL},NULL,NULL,0,NULL,ruled,1};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static bool definition_1(run *,activation *,size_t,cell *);
static __attribute__((noinline,unused)) bool definition_1(run *r,activation *caller,size_t call,cell *pass) {
cell frame[3]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
int b;
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
b=a1_match(r,&f,6); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,4)) goto stop;
if(!a1_release(r,&f,1,false)) return false;
} else if(b==1) {
if(!a1_step(r,&f,5)) goto stop;
if(!a1_release(r,&f,1,false)) return false;
}
if(!a1_return(r,&f,2)) goto stop;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=3;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[4]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_open(r,&f,3)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_step(r,&f,3)) goto stop;
{ cell pass[1]={frame[2]};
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
if(i==0) return read?"empty read source f.n":"empty f.n";
if(i==1) return read?"empty read source f.cell.1":"empty f.cell.1";
if(i==2) return read?"empty read source f.t1":"empty f.t1";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 3:
if(i==0) return "full destination f.n";
if(i==1) return "full destination f.cell.1";
if(i==2) return "full destination f.t1";
break;
} return a1_full(i); }
