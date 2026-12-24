#include "a1.h"
ticket loom_a1_tickets[23]={0};
uint64_t loom_a1_visits[22]={0};
cell loom_a1_projection={0};
static const size_t args_3[]={1,2};
static const size_t args_6[]={4,5};
static const size_t args_9[]={7,8};
static const size_t args_12[]={10,11};
static const size_t args_14[]={13};
static const size_t args_17[]={15,16};
static const size_t args_19[]={17,18};
static const size_t args_20[]={6,9,12,14,19};
static const size_t args_21[]={3,20};
static const size_t written[]={2,5,8,11,16,18,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"x","d.x",NULL,LOCAL,0,0,3,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"y","d.y","y",LITERAL,0,0,3,2,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"pair","d.pair",NULL,TUPLE,0,0,21,1,"d",NULL,2,0,4,args_3,NULL,0,0,0,NULL,NULL},
{"x_copy6","d.x_copy6",NULL,LOCAL,0,0,6,1,"d",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy7","d.y_copy7","y",LITERAL,0,0,6,2,"d",NULL,0,0,6,NULL,NULL,0,0,0,NULL,NULL},
{"add","d.add",NULL,ADD,0,0,20,1,"d",NULL,2,0,7,args_6,NULL,0,0,0,NULL,NULL},
{"x_copy9","d.x_copy9",NULL,LOCAL,0,0,9,1,"d",NULL,0,0,8,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy10","d.y_copy10","y",LITERAL,0,0,9,2,"d",NULL,0,0,9,NULL,NULL,0,0,0,NULL,NULL},
{"sub","d.sub",NULL,SUB,0,0,20,2,"d",NULL,2,0,10,args_9,NULL,0,0,0,NULL,NULL},
{"x_copy12","d.x_copy12",NULL,LOCAL,0,0,12,1,"d",NULL,0,0,11,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy13","d.y_copy13","y",LITERAL,0,0,12,2,"d",NULL,0,0,12,NULL,NULL,0,0,0,NULL,NULL},
{"compare","d.compare",NULL,COMPARE,0,0,20,3,"d",NULL,2,0,13,args_12,NULL,0,0,0,NULL,NULL},
{"l","d.l",NULL,LOCAL,0,0,14,1,"d",NULL,0,1,14,NULL,NULL,21,0,0,NULL,NULL},
{"ln","d.ln",NULL,LENGTH,0,0,20,4,"d",NULL,1,0,15,args_14,NULL,0,0,0,NULL,NULL},
{"x_copy18","d.x_copy18",NULL,LOCAL,0,0,17,1,"d",NULL,0,0,16,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy19","d.y_copy19","y",LITERAL,0,0,17,2,"d",NULL,0,0,17,NULL,NULL,0,0,0,NULL,NULL},
{"pair_copy17","d.pair_copy17",NULL,TUPLE,0,0,19,1,"d",NULL,2,0,18,args_17,NULL,0,0,0,NULL,NULL},
{"z","d.z","zero",LITERAL,0,0,19,2,"d",NULL,0,0,19,NULL,NULL,0,0,0,NULL,NULL},
{"get","d.get",NULL,GET,0,0,20,5,"d",NULL,2,0,20,args_19,NULL,0,0,0,NULL,NULL},
{"body","d.body",NULL,TUPLE,0,0,21,2,"d",NULL,5,0,21,args_20,NULL,0,0,0,NULL,NULL},
{"root","d.root",NULL,LET,0,0,0,0,"d",NULL,2,1,21,args_21,NULL,0,0,0,NULL,NULL},
};
static const image program={"782b6ee54c9abd7a1836bef60df31d2be0c44847b9b3f9506f8cd5327cada11f","\141\063\142\055\160\141\151\162","d","d.p",nodes,22,23,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,6,0,3,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,NULL,0,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[22]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,3,false)) return M1_INVALID;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_bind(r,&f,21)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_release(r,&f,6,false)) return M1_INVALID;
if(!a1_release(r,&f,5,false)) return M1_INVALID;
if(!a1_step(r,&f,7)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
if(!a1_step(r,&f,9)) goto stop;
if(!a1_release(r,&f,9,false)) return M1_INVALID;
if(!a1_release(r,&f,8,false)) return M1_INVALID;
if(!a1_step(r,&f,10)) goto stop;
if(!a1_step(r,&f,11)) goto stop;
if(!a1_step(r,&f,12)) goto stop;
if(!a1_release(r,&f,12,false)) return M1_INVALID;
if(!a1_release(r,&f,11,false)) return M1_INVALID;
if(!a1_step(r,&f,13)) goto stop;
if(!a1_step(r,&f,14)) goto stop;
if(!a1_release(r,&f,14,false)) return M1_INVALID;
if(!a1_step(r,&f,15)) goto stop;
if(!a1_step(r,&f,16)) goto stop;
if(!a1_step(r,&f,17)) goto stop;
if(!a1_release(r,&f,17,false)) return M1_INVALID;
if(!a1_release(r,&f,16,false)) return M1_INVALID;
if(!a1_step(r,&f,18)) goto stop;
if(!a1_step(r,&f,19)) goto stop;
if(!a1_release(r,&f,19,false)) return M1_INVALID;
if(!a1_release(r,&f,18,false)) return M1_INVALID;
if(!a1_step(r,&f,20)) goto stop;
if(!a1_release(r,&f,20,false)) return M1_INVALID;
if(!a1_release(r,&f,15,false)) return M1_INVALID;
if(!a1_release(r,&f,13,false)) return M1_INVALID;
if(!a1_release(r,&f,10,false)) return M1_INVALID;
if(!a1_release(r,&f,7,false)) return M1_INVALID;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_move(r,&f,21)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=22;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source d.root":"empty d.root";
if(i==2) return read?"empty read source t1":"empty t1";
if(i==3) return read?"empty read source t2":"empty t2";
if(i==4) return read?"empty read source t3":"empty t3";
if(i==5) return read?"empty read source t4":"empty t4";
if(i==6) return read?"empty read source t5":"empty t5";
if(i==7) return read?"empty read source t6":"empty t6";
if(i==8) return read?"empty read source t7":"empty t7";
if(i==9) return read?"empty read source t8":"empty t8";
if(i==10) return read?"empty read source t9":"empty t9";
if(i==11) return read?"empty read source t10":"empty t10";
if(i==12) return read?"empty read source t11":"empty t11";
if(i==13) return read?"empty read source t12":"empty t12";
if(i==14) return read?"empty read source t13":"empty t13";
if(i==15) return read?"empty read source t14":"empty t14";
if(i==16) return read?"empty read source t15":"empty t15";
if(i==17) return read?"empty read source t16":"empty t16";
if(i==18) return read?"empty read source t17":"empty t17";
if(i==19) return read?"empty read source t18":"empty t18";
if(i==20) return read?"empty read source t19":"empty t19";
if(i==21) return read?"empty read source t20":"empty t20";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.root";
if(i==2) return "full destination t1";
if(i==3) return "full destination t2";
if(i==4) return "full destination t3";
if(i==5) return "full destination t4";
if(i==6) return "full destination t5";
if(i==7) return "full destination t6";
if(i==8) return "full destination t7";
if(i==9) return "full destination t8";
if(i==10) return "full destination t9";
if(i==11) return "full destination t10";
if(i==12) return "full destination t11";
if(i==13) return "full destination t12";
if(i==14) return "full destination t13";
if(i==15) return "full destination t14";
if(i==16) return "full destination t15";
if(i==17) return "full destination t16";
if(i==18) return "full destination t17";
if(i==19) return "full destination t18";
if(i==20) return "full destination t19";
if(i==21) return "full destination t20";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
} return a1_full(i); }
