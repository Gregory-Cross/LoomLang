#include "a1.h"
ticket loom_a1_tickets[44]={0};
uint64_t loom_a1_visits[43]={0};
cell loom_a1_projection={0};
static const size_t args_3[]={1,2};
static const size_t args_6[]={4,5};
static const size_t args_9[]={7,8};
static const size_t args_12[]={10,11};
static const size_t args_15[]={13,14};
static const size_t args_18[]={16,17};
static const size_t args_21[]={19,20};
static const size_t args_24[]={22,23};
static const size_t args_27[]={25,26};
static const size_t args_30[]={28,29};
static const size_t args_33[]={31,32};
static const size_t args_35[]={34};
static const size_t args_38[]={36,37};
static const size_t args_40[]={38,39};
static const size_t args_41[]={6,9,12,15,18,21,24,27,30,33,35,40};
static const size_t args_42[]={3,41};
static const size_t written[]={2,5,8,11,14,17,20,23,26,29,32,37,39,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"x","d.x",NULL,LOCAL,0,0,3,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"y","d.y","y",LITERAL,0,0,3,2,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"pair","d.pair",NULL,TUPLE,0,0,42,1,"d",NULL,2,0,4,args_3,NULL,0,0,0,NULL,NULL},
{"x_copy6","d.x_copy6",NULL,LOCAL,0,0,6,1,"d",NULL,0,0,5,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy7","d.y_copy7","y",LITERAL,0,0,6,2,"d",NULL,0,0,6,NULL,NULL,0,0,0,NULL,NULL},
{"add","d.add",NULL,ADD,0,0,41,1,"d",NULL,2,0,7,args_6,NULL,0,0,0,NULL,NULL},
{"x_copy9","d.x_copy9",NULL,LOCAL,0,0,9,1,"d",NULL,0,0,8,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy10","d.y_copy10","y",LITERAL,0,0,9,2,"d",NULL,0,0,9,NULL,NULL,0,0,0,NULL,NULL},
{"sub","d.sub",NULL,SUB,0,0,41,2,"d",NULL,2,0,10,args_9,NULL,0,0,0,NULL,NULL},
{"x_copy12","d.x_copy12",NULL,LOCAL,0,0,12,1,"d",NULL,0,0,11,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy13","d.y_copy13","y",LITERAL,0,0,12,2,"d",NULL,0,0,12,NULL,NULL,0,0,0,NULL,NULL},
{"compare","d.compare",NULL,COMPARE,0,0,41,3,"d",NULL,2,0,13,args_12,NULL,0,0,0,NULL,NULL},
{"x_copy15","d.x_copy15",NULL,LOCAL,0,0,15,1,"d",NULL,0,0,14,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy16","d.y_copy16","y",LITERAL,0,0,15,2,"d",NULL,0,0,15,NULL,NULL,0,0,0,NULL,NULL},
{"mul","d.mul",NULL,MUL,0,0,41,4,"d",NULL,2,0,16,args_15,NULL,0,0,0,NULL,NULL},
{"x_copy18","d.x_copy18",NULL,LOCAL,0,0,18,1,"d",NULL,0,0,17,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy19","d.y_copy19","y",LITERAL,0,0,18,2,"d",NULL,0,0,18,NULL,NULL,0,0,0,NULL,NULL},
{"divmod","d.divmod",NULL,DIVMOD,0,0,41,5,"d",NULL,2,0,19,args_18,NULL,0,0,0,NULL,NULL},
{"x_copy21","d.x_copy21",NULL,LOCAL,0,0,21,1,"d",NULL,0,0,20,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy22","d.y_copy22","y",LITERAL,0,0,21,2,"d",NULL,0,0,21,NULL,NULL,0,0,0,NULL,NULL},
{"shl","d.shl",NULL,SHL,0,0,41,6,"d",NULL,2,0,22,args_21,NULL,0,0,0,NULL,NULL},
{"x_copy24","d.x_copy24",NULL,LOCAL,0,0,24,1,"d",NULL,0,0,23,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy25","d.y_copy25","y",LITERAL,0,0,24,2,"d",NULL,0,0,24,NULL,NULL,0,0,0,NULL,NULL},
{"shr","d.shr",NULL,SHR,0,0,41,7,"d",NULL,2,0,25,args_24,NULL,0,0,0,NULL,NULL},
{"x_copy27","d.x_copy27",NULL,LOCAL,0,0,27,1,"d",NULL,0,0,26,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy28","d.y_copy28","y",LITERAL,0,0,27,2,"d",NULL,0,0,27,NULL,NULL,0,0,0,NULL,NULL},
{"and","d.and",NULL,AND,0,0,41,8,"d",NULL,2,0,28,args_27,NULL,0,0,0,NULL,NULL},
{"x_copy30","d.x_copy30",NULL,LOCAL,0,0,30,1,"d",NULL,0,0,29,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy31","d.y_copy31","y",LITERAL,0,0,30,2,"d",NULL,0,0,30,NULL,NULL,0,0,0,NULL,NULL},
{"or","d.or",NULL,OR,0,0,41,9,"d",NULL,2,0,31,args_30,NULL,0,0,0,NULL,NULL},
{"x_copy33","d.x_copy33",NULL,LOCAL,0,0,33,1,"d",NULL,0,0,32,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy34","d.y_copy34","y",LITERAL,0,0,33,2,"d",NULL,0,0,33,NULL,NULL,0,0,0,NULL,NULL},
{"xor","d.xor",NULL,XOR,0,0,41,10,"d",NULL,2,0,34,args_33,NULL,0,0,0,NULL,NULL},
{"l","d.l",NULL,LOCAL,0,0,35,1,"d",NULL,0,1,35,NULL,NULL,42,0,0,NULL,NULL},
{"ln","d.ln",NULL,LENGTH,0,0,41,11,"d",NULL,1,0,36,args_35,NULL,0,0,0,NULL,NULL},
{"x_copy39","d.x_copy39",NULL,LOCAL,0,0,38,1,"d",NULL,0,0,37,NULL,NULL,0,0,0,NULL,NULL},
{"y_copy40","d.y_copy40","y",LITERAL,0,0,38,2,"d",NULL,0,0,38,NULL,NULL,0,0,0,NULL,NULL},
{"pair_copy38","d.pair_copy38",NULL,TUPLE,0,0,40,1,"d",NULL,2,0,39,args_38,NULL,0,0,0,NULL,NULL},
{"z","d.z","zero",LITERAL,0,0,40,2,"d",NULL,0,0,40,NULL,NULL,0,0,0,NULL,NULL},
{"get","d.get",NULL,GET,0,0,41,12,"d",NULL,2,0,41,args_40,NULL,0,0,0,NULL,NULL},
{"body","d.body",NULL,TUPLE,0,0,42,2,"d",NULL,12,0,42,args_41,NULL,0,0,0,NULL,NULL},
{"root","d.root",NULL,LET,0,0,0,0,"d",NULL,2,1,42,args_42,NULL,0,0,0,NULL,NULL},
};
static const image program={"ab915a0a355fc5b1b81241d32abc08f5e4fcab47ffd759c712dedd07872f375d","\141\064\055\160\141\151\162","d","d.p",nodes,43,44,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,13,0,4,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,NULL,0,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[43]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,3,false)) return M1_INVALID;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_bind(r,&f,42)) goto stop;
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
if(!a1_step(r,&f,15)) goto stop;
if(!a1_release(r,&f,15,false)) return M1_INVALID;
if(!a1_release(r,&f,14,false)) return M1_INVALID;
if(!a1_step(r,&f,16)) goto stop;
if(!a1_step(r,&f,17)) goto stop;
if(!a1_step(r,&f,18)) goto stop;
if(!a1_release(r,&f,18,false)) return M1_INVALID;
if(!a1_release(r,&f,17,false)) return M1_INVALID;
if(!a1_step(r,&f,19)) goto stop;
if(!a1_step(r,&f,20)) goto stop;
if(!a1_step(r,&f,21)) goto stop;
if(!a1_release(r,&f,21,false)) return M1_INVALID;
if(!a1_release(r,&f,20,false)) return M1_INVALID;
if(!a1_step(r,&f,22)) goto stop;
if(!a1_step(r,&f,23)) goto stop;
if(!a1_step(r,&f,24)) goto stop;
if(!a1_release(r,&f,24,false)) return M1_INVALID;
if(!a1_release(r,&f,23,false)) return M1_INVALID;
if(!a1_step(r,&f,25)) goto stop;
if(!a1_step(r,&f,26)) goto stop;
if(!a1_step(r,&f,27)) goto stop;
if(!a1_release(r,&f,27,false)) return M1_INVALID;
if(!a1_release(r,&f,26,false)) return M1_INVALID;
if(!a1_step(r,&f,28)) goto stop;
if(!a1_step(r,&f,29)) goto stop;
if(!a1_step(r,&f,30)) goto stop;
if(!a1_release(r,&f,30,false)) return M1_INVALID;
if(!a1_release(r,&f,29,false)) return M1_INVALID;
if(!a1_step(r,&f,31)) goto stop;
if(!a1_step(r,&f,32)) goto stop;
if(!a1_step(r,&f,33)) goto stop;
if(!a1_release(r,&f,33,false)) return M1_INVALID;
if(!a1_release(r,&f,32,false)) return M1_INVALID;
if(!a1_step(r,&f,34)) goto stop;
if(!a1_step(r,&f,35)) goto stop;
if(!a1_release(r,&f,35,false)) return M1_INVALID;
if(!a1_step(r,&f,36)) goto stop;
if(!a1_step(r,&f,37)) goto stop;
if(!a1_step(r,&f,38)) goto stop;
if(!a1_release(r,&f,38,false)) return M1_INVALID;
if(!a1_release(r,&f,37,false)) return M1_INVALID;
if(!a1_step(r,&f,39)) goto stop;
if(!a1_step(r,&f,40)) goto stop;
if(!a1_release(r,&f,40,false)) return M1_INVALID;
if(!a1_release(r,&f,39,false)) return M1_INVALID;
if(!a1_step(r,&f,41)) goto stop;
if(!a1_release(r,&f,41,false)) return M1_INVALID;
if(!a1_release(r,&f,36,false)) return M1_INVALID;
if(!a1_release(r,&f,34,false)) return M1_INVALID;
if(!a1_release(r,&f,31,false)) return M1_INVALID;
if(!a1_release(r,&f,28,false)) return M1_INVALID;
if(!a1_release(r,&f,25,false)) return M1_INVALID;
if(!a1_release(r,&f,22,false)) return M1_INVALID;
if(!a1_release(r,&f,19,false)) return M1_INVALID;
if(!a1_release(r,&f,16,false)) return M1_INVALID;
if(!a1_release(r,&f,13,false)) return M1_INVALID;
if(!a1_release(r,&f,10,false)) return M1_INVALID;
if(!a1_release(r,&f,7,false)) return M1_INVALID;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_move(r,&f,42)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=43;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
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
if(i==22) return read?"empty read source t21":"empty t21";
if(i==23) return read?"empty read source t22":"empty t22";
if(i==24) return read?"empty read source t23":"empty t23";
if(i==25) return read?"empty read source t24":"empty t24";
if(i==26) return read?"empty read source t25":"empty t25";
if(i==27) return read?"empty read source t26":"empty t26";
if(i==28) return read?"empty read source t27":"empty t27";
if(i==29) return read?"empty read source t28":"empty t28";
if(i==30) return read?"empty read source t29":"empty t29";
if(i==31) return read?"empty read source t30":"empty t30";
if(i==32) return read?"empty read source t31":"empty t31";
if(i==33) return read?"empty read source t32":"empty t32";
if(i==34) return read?"empty read source t33":"empty t33";
if(i==35) return read?"empty read source t34":"empty t34";
if(i==36) return read?"empty read source t35":"empty t35";
if(i==37) return read?"empty read source t36":"empty t36";
if(i==38) return read?"empty read source t37":"empty t37";
if(i==39) return read?"empty read source t38":"empty t38";
if(i==40) return read?"empty read source t39":"empty t39";
if(i==41) return read?"empty read source t40":"empty t40";
if(i==42) return read?"empty read source t41":"empty t41";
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
if(i==22) return "full destination t21";
if(i==23) return "full destination t22";
if(i==24) return "full destination t23";
if(i==25) return "full destination t24";
if(i==26) return "full destination t25";
if(i==27) return "full destination t26";
if(i==28) return "full destination t27";
if(i==29) return "full destination t28";
if(i==30) return "full destination t29";
if(i==31) return "full destination t30";
if(i==32) return "full destination t31";
if(i==33) return "full destination t32";
if(i==34) return "full destination t33";
if(i==35) return "full destination t34";
if(i==36) return "full destination t35";
if(i==37) return "full destination t36";
if(i==38) return "full destination t37";
if(i==39) return "full destination t38";
if(i==40) return "full destination t39";
if(i==41) return "full destination t40";
if(i==42) return "full destination t41";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
} return a1_full(i); }
