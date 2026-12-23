#include "a1.h"
ticket loom_a1_tickets[19]={0};
uint64_t loom_a1_visits[18]={0};
cell loom_a1_projection={0};
static const size_t args_3[]={2,1};
static const size_t args_4[]={3};
static const size_t args_6[]={4,5};
static const size_t args_9[]={7,8};
static const size_t args_13[]={10,11,12};
static const size_t args_15[]={13,14};
static const size_t args_16[]={9,15};
static const size_t args_17[]={6,16};
static const size_t written[]={1,5,7,10,11,14,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"n4","d.n4","v3",LITERAL,0,0,3,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"n5","d.n5",NULL,LOCAL,0,0,3,2,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"n3","d.n3",NULL,ADD,0,0,4,1,"d",NULL,2,0,3,args_3,NULL,0,0,0,NULL,NULL},
{"n2","d.n2",NULL,TUPLE,0,0,6,1,"d",NULL,1,0,4,args_4,NULL,0,0,0,NULL,NULL},
{"n6","d.n6","v2",LITERAL,0,0,6,2,"d",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"n1","d.n1",NULL,GET,0,0,17,1,"d",NULL,2,0,6,args_6,NULL,0,0,0,NULL,NULL},
{"n9","d.n9","v3",LITERAL,0,0,9,1,"d",NULL,0,0,7,NULL,NULL,0,0,0,NULL,NULL},
{"n10","d.n10",NULL,LOCAL,0,0,9,2,"d",NULL,0,0,8,NULL,NULL,0,0,0,NULL,NULL},
{"n8","d.n8",NULL,ADD,0,0,16,1,"d",NULL,2,0,9,args_9,NULL,0,0,0,NULL,NULL},
{"n13","d.n13","v0",LITERAL,0,0,13,1,"d",NULL,0,0,10,NULL,NULL,0,0,0,NULL,NULL},
{"n14","d.n14","v0",LITERAL,0,0,13,2,"d",NULL,0,0,11,NULL,NULL,0,0,0,NULL,NULL},
{"n15","d.n15",NULL,LOCAL,0,0,13,3,"d",NULL,0,0,12,NULL,NULL,0,0,0,NULL,NULL},
{"n12","d.n12",NULL,TUPLE,0,0,15,1,"d",NULL,3,0,13,args_13,NULL,0,0,0,NULL,NULL},
{"n16","d.n16","v2",LITERAL,0,0,15,2,"d",NULL,0,0,14,NULL,NULL,0,0,0,NULL,NULL},
{"n11","d.n11",NULL,GET,0,0,16,2,"d",NULL,2,0,15,args_15,NULL,0,0,0,NULL,NULL},
{"n7","d.n7",NULL,ADD,0,0,17,2,"d",NULL,2,0,16,args_16,NULL,0,0,0,NULL,NULL},
{"n0","d.n0",NULL,SUB,0,0,0,0,"d",NULL,2,0,17,args_17,NULL,0,0,0,NULL,NULL},
};
static const image program={"db01f005e5184981cf05e9dc9e9a125ac6949bc35aed7374c279d15689f0d29c","\141\063\141\055\160\141\151\162","d","d.p",nodes,18,19,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,6,0,3,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,NULL,0,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[18]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_release(r,&f,3,false)) return M1_INVALID;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_release(r,&f,5,false)) return M1_INVALID;
if(!a1_release(r,&f,4,false)) return M1_INVALID;
if(!a1_step(r,&f,7)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
if(!a1_step(r,&f,9)) goto stop;
if(!a1_release(r,&f,8,false)) return M1_INVALID;
if(!a1_release(r,&f,7,false)) return M1_INVALID;
if(!a1_step(r,&f,10)) goto stop;
if(!a1_step(r,&f,11)) goto stop;
if(!a1_step(r,&f,12)) goto stop;
if(!a1_step(r,&f,13)) goto stop;
if(!a1_release(r,&f,12,false)) return M1_INVALID;
if(!a1_release(r,&f,11,false)) return M1_INVALID;
if(!a1_release(r,&f,10,false)) return M1_INVALID;
if(!a1_step(r,&f,14)) goto stop;
if(!a1_step(r,&f,15)) goto stop;
if(!a1_release(r,&f,14,false)) return M1_INVALID;
if(!a1_release(r,&f,13,false)) return M1_INVALID;
if(!a1_step(r,&f,16)) goto stop;
if(!a1_release(r,&f,15,false)) return M1_INVALID;
if(!a1_release(r,&f,9,false)) return M1_INVALID;
if(!a1_step(r,&f,17)) goto stop;
if(!a1_release(r,&f,16,false)) return M1_INVALID;
if(!a1_release(r,&f,6,false)) return M1_INVALID;
if(!a1_move(r,&f,17)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=18;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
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
if(i==4) return read?"empty read source t4":"empty t4";
if(i==5) return read?"empty read source t5":"empty t5";
if(i==6) return read?"empty read source t6":"empty t6";
if(i==7) return read?"empty read source t7":"empty t7";
if(i==8) return read?"empty read source t8":"empty t8";
if(i==9) return read?"empty read source t9":"empty t9";
if(i==10) return read?"empty read source t10":"empty t10";
if(i==11) return read?"empty read source t11":"empty t11";
if(i==12) return read?"empty read source t12":"empty t12";
if(i==13) return read?"empty read source t13":"empty t13";
if(i==14) return read?"empty read source t14":"empty t14";
if(i==15) return read?"empty read source t15":"empty t15";
if(i==16) return read?"empty read source t16":"empty t16";
if(i==17) return read?"empty read source t17":"empty t17";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination t1";
if(i==2) return "full destination t2";
if(i==3) return "full destination t3";
if(i==4) return "full destination t4";
if(i==5) return "full destination t5";
if(i==6) return "full destination t6";
if(i==7) return "full destination t7";
if(i==8) return "full destination t8";
if(i==9) return "full destination t9";
if(i==10) return "full destination t10";
if(i==11) return "full destination t11";
if(i==12) return "full destination t12";
if(i==13) return "full destination t13";
if(i==14) return "full destination t14";
if(i==15) return "full destination t15";
if(i==16) return "full destination t16";
if(i==17) return "full destination t17";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
} return a1_full(i); }
