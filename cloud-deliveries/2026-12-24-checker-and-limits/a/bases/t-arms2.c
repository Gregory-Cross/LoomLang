#include "a1.h"
ticket loom_a1_tickets[15]={0};
uint64_t loom_a1_visits[15]={0};
cell loom_a1_projection={0};
open_subject loom_a1_subjects[1]={0};
static const size_t args_4[]={1,2,3};
static const size_t args_5[]={4};
static const size_t args_9[]={6,7,8};
static const arm arms_9[]={{1,1,"d.n6.b0"}};
static const size_t args_12[]={10,11};
static const size_t args_13[]={9,12};
static const size_t args_14[]={5,13};
static const size_t written[]={2,7,3,10,0};
static const m1_choice declared[]={{"b","1"},{"a","2"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"},{"b","1"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"s-0","d.s-0",NULL,LOCAL,0,0,4,1,"d",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2511","d.\303\2511","v2",LITERAL,0,0,4,2,"d",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2512","d.\303\2512","t",LITERAL,0,0,4,3,"d",NULL,0,0,6,NULL,NULL,0,0,0,NULL,NULL},
{"\303\2513","d.\303\2513",NULL,TUPLE,0,0,5,1,"d",NULL,3,0,7,args_4,NULL,0,0,0,NULL,NULL},
{"n4","d.n4",NULL,CASE,0,0,14,1,"d",NULL,1,0,8,args_5,NULL,0,0,1,NULL,NULL},
{"n5","d.n5",NULL,LOCAL,0,0,9,1,"d",NULL,0,0,9,NULL,NULL,0,0,0,NULL,NULL},
{"s-7","d.s-7","y\077",LITERAL,0,0,9,2,"d",NULL,0,0,10,NULL,NULL,0,0,0,NULL,NULL},
{"s-8","d.s-8",NULL,LOCAL,0,0,9,3,"d",NULL,0,0,10,NULL,NULL,0,0,0,NULL,NULL},
{"n6","d.n6",NULL,ANALYSIS,0,0,13,1,"d",NULL,3,0,10,args_9,NULL,0,3,1,arms_9,NULL},
{"s-10","d.s-10","v1",LITERAL,0,0,12,1,"d",NULL,0,0,11,NULL,NULL,0,0,0,NULL,NULL},
{"n12","d.n12",NULL,LOCAL,0,0,12,2,"d",NULL,0,2,12,NULL,NULL,13,0,0,NULL,NULL},
{"s-11","d.s-11",NULL,LET,0,0,13,2,"d",NULL,2,3,12,args_12,NULL,0,0,0,NULL,NULL},
{"\303\2519","d.\303\2519",NULL,LET,0,0,14,2,"d",NULL,2,2,12,args_13,NULL,0,0,0,NULL,NULL},
{"n13","d.n13",NULL,SUB,0,0,0,0,"d",NULL,2,0,13,args_14,NULL,0,0,0,NULL,NULL},
};
static const image program={"b94ec52db899dc2b12a68a02d490fa7c918bb9a8831543fb2198dd52c5797d3d","\141\063\142\055\160\141\151\162","d","d.p",nodes,15,15,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,4,0,3,declared,2,choices,5,spoiled,0,{NULL,NULL},NULL,loom_a1_subjects,1,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[14]={0}; activation f={.cells=frame};
int b;
if(!a1_step(r,&f,0)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_release(r,&f,6,false)) return M1_INVALID;
if(!a1_release(r,&f,5,false)) return M1_INVALID;
if(!a1_release(r,&f,4,false)) return M1_INVALID;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_release(r,&f,7,false)) return M1_INVALID;
if(!a1_enter(r,&f,9)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
b=a1_select(r,&f,9); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,7)) goto stop;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
} else if(b==1) {
if(!a1_step(r,&f,8)) goto stop;
}
if(!a1_bind(r,&f,13)) goto stop;
if(!a1_step(r,&f,10)) goto stop;
if(!a1_bind(r,&f,12)) goto stop;
if(!a1_step(r,&f,11)) goto stop;
if(!a1_release(r,&f,3,false)) return M1_INVALID;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_step(r,&f,14)) goto stop;
if(!a1_release(r,&f,12,false)) return M1_INVALID;
if(!a1_release(r,&f,8,false)) return M1_INVALID;
if(!a1_move(r,&f,13)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=14;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source d.n6.b0":"empty d.n6.b0";
if(i==2) return read?"empty read source d.\303\2519":"empty d.\303\2519";
if(i==3) return read?"empty read source d.s-11":"empty d.s-11";
if(i==4) return read?"empty read source t1":"empty t1";
if(i==5) return read?"empty read source t2":"empty t2";
if(i==6) return read?"empty read source t3":"empty t3";
if(i==7) return read?"empty read source t4":"empty t4";
if(i==8) return read?"empty read source t5":"empty t5";
if(i==9) return read?"empty read source t6":"empty t6";
if(i==10) return read?"empty read source t7":"empty t7";
if(i==11) return read?"empty read source t8":"empty t8";
if(i==12) return read?"empty read source t9":"empty t9";
if(i==13) return read?"empty read source t10":"empty t10";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.n6.b0";
if(i==2) return "full destination d.\303\2519";
if(i==3) return "full destination d.s-11";
if(i==4) return "full destination t1";
if(i==5) return "full destination t2";
if(i==6) return "full destination t3";
if(i==7) return "full destination t4";
if(i==8) return "full destination t5";
if(i==9) return "full destination t6";
if(i==10) return "full destination t7";
if(i==11) return "full destination t8";
if(i==12) return "full destination t9";
if(i==13) return "full destination t10";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
} return a1_full(i); }
