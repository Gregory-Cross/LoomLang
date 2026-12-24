#include "a1.h"
ticket loom_a1_tickets[63]={0};
uint64_t loom_a1_visits[62]={0};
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
static const size_t args_36[]={34,35};
static const size_t args_39[]={37,38};
static const size_t args_42[]={40,41};
static const size_t args_45[]={43,44};
static const size_t args_47[]={45,46};
static const size_t args_48[]={42,47};
static const size_t args_49[]={39,48};
static const size_t args_50[]={36,49};
static const size_t args_51[]={33,50};
static const size_t args_52[]={30,51};
static const size_t args_53[]={27,52};
static const size_t args_54[]={24,53};
static const size_t args_55[]={21,54};
static const size_t args_56[]={18,55};
static const size_t args_57[]={15,56};
static const size_t args_58[]={12,57};
static const size_t args_59[]={9,58};
static const size_t args_60[]={6,59};
static const size_t args_61[]={3,60};
static const size_t written[]={0};
static const m1_choice declared[]={{"a","2"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"a0","d.a0",NULL,LOCAL,0,0,3,1,"d",NULL,0,0,16,NULL,NULL,0,0,0,NULL,NULL},
{"b0","d.b0",NULL,LOCAL,0,0,3,2,"d",NULL,0,0,17,NULL,NULL,0,0,0,NULL,NULL},
{"t0","d.t0",NULL,TUPLE,0,0,61,1,"d",NULL,2,0,18,args_3,NULL,0,0,0,NULL,NULL},
{"a1","d.a1",NULL,LOCAL,0,0,6,1,"d",NULL,0,1,19,NULL,NULL,61,0,0,NULL,NULL},
{"b1","d.b1",NULL,LOCAL,0,0,6,2,"d",NULL,0,1,20,NULL,NULL,61,0,0,NULL,NULL},
{"t1","d.t1",NULL,TUPLE,0,0,60,1,"d",NULL,2,0,21,args_6,NULL,0,0,0,NULL,NULL},
{"a2","d.a2",NULL,LOCAL,0,0,9,1,"d",NULL,0,2,22,NULL,NULL,60,0,0,NULL,NULL},
{"b2","d.b2",NULL,LOCAL,0,0,9,2,"d",NULL,0,2,23,NULL,NULL,60,0,0,NULL,NULL},
{"t2","d.t2",NULL,TUPLE,0,0,59,1,"d",NULL,2,0,24,args_9,NULL,0,0,0,NULL,NULL},
{"a3","d.a3",NULL,LOCAL,0,0,12,1,"d",NULL,0,3,25,NULL,NULL,59,0,0,NULL,NULL},
{"b3","d.b3",NULL,LOCAL,0,0,12,2,"d",NULL,0,3,26,NULL,NULL,59,0,0,NULL,NULL},
{"t3","d.t3",NULL,TUPLE,0,0,58,1,"d",NULL,2,0,27,args_12,NULL,0,0,0,NULL,NULL},
{"a4","d.a4",NULL,LOCAL,0,0,15,1,"d",NULL,0,4,28,NULL,NULL,58,0,0,NULL,NULL},
{"b4","d.b4",NULL,LOCAL,0,0,15,2,"d",NULL,0,4,29,NULL,NULL,58,0,0,NULL,NULL},
{"t4","d.t4",NULL,TUPLE,0,0,57,1,"d",NULL,2,0,30,args_15,NULL,0,0,0,NULL,NULL},
{"a5","d.a5",NULL,LOCAL,0,0,18,1,"d",NULL,0,5,31,NULL,NULL,57,0,0,NULL,NULL},
{"b5","d.b5",NULL,LOCAL,0,0,18,2,"d",NULL,0,5,32,NULL,NULL,57,0,0,NULL,NULL},
{"t5","d.t5",NULL,TUPLE,0,0,56,1,"d",NULL,2,0,33,args_18,NULL,0,0,0,NULL,NULL},
{"a6","d.a6",NULL,LOCAL,0,0,21,1,"d",NULL,0,6,34,NULL,NULL,56,0,0,NULL,NULL},
{"b6","d.b6",NULL,LOCAL,0,0,21,2,"d",NULL,0,6,35,NULL,NULL,56,0,0,NULL,NULL},
{"t6","d.t6",NULL,TUPLE,0,0,55,1,"d",NULL,2,0,36,args_21,NULL,0,0,0,NULL,NULL},
{"a7","d.a7",NULL,LOCAL,0,0,24,1,"d",NULL,0,7,37,NULL,NULL,55,0,0,NULL,NULL},
{"b7","d.b7",NULL,LOCAL,0,0,24,2,"d",NULL,0,7,38,NULL,NULL,55,0,0,NULL,NULL},
{"t7","d.t7",NULL,TUPLE,0,0,54,1,"d",NULL,2,0,39,args_24,NULL,0,0,0,NULL,NULL},
{"a8","d.a8",NULL,LOCAL,0,0,27,1,"d",NULL,0,8,40,NULL,NULL,54,0,0,NULL,NULL},
{"b8","d.b8",NULL,LOCAL,0,0,27,2,"d",NULL,0,8,41,NULL,NULL,54,0,0,NULL,NULL},
{"t8","d.t8",NULL,TUPLE,0,0,53,1,"d",NULL,2,0,42,args_27,NULL,0,0,0,NULL,NULL},
{"a9","d.a9",NULL,LOCAL,0,0,30,1,"d",NULL,0,9,43,NULL,NULL,53,0,0,NULL,NULL},
{"b9","d.b9",NULL,LOCAL,0,0,30,2,"d",NULL,0,9,44,NULL,NULL,53,0,0,NULL,NULL},
{"t9","d.t9",NULL,TUPLE,0,0,52,1,"d",NULL,2,0,45,args_30,NULL,0,0,0,NULL,NULL},
{"a10","d.a10",NULL,LOCAL,0,0,33,1,"d",NULL,0,10,46,NULL,NULL,52,0,0,NULL,NULL},
{"b10","d.b10",NULL,LOCAL,0,0,33,2,"d",NULL,0,10,47,NULL,NULL,52,0,0,NULL,NULL},
{"t10","d.t10",NULL,TUPLE,0,0,51,1,"d",NULL,2,0,48,args_33,NULL,0,0,0,NULL,NULL},
{"a11","d.a11",NULL,LOCAL,0,0,36,1,"d",NULL,0,11,49,NULL,NULL,51,0,0,NULL,NULL},
{"b11","d.b11",NULL,LOCAL,0,0,36,2,"d",NULL,0,11,50,NULL,NULL,51,0,0,NULL,NULL},
{"t11","d.t11",NULL,TUPLE,0,0,50,1,"d",NULL,2,0,51,args_36,NULL,0,0,0,NULL,NULL},
{"a12","d.a12",NULL,LOCAL,0,0,39,1,"d",NULL,0,12,52,NULL,NULL,50,0,0,NULL,NULL},
{"b12","d.b12",NULL,LOCAL,0,0,39,2,"d",NULL,0,12,53,NULL,NULL,50,0,0,NULL,NULL},
{"t12","d.t12",NULL,TUPLE,0,0,49,1,"d",NULL,2,0,54,args_39,NULL,0,0,0,NULL,NULL},
{"a13","d.a13",NULL,LOCAL,0,0,42,1,"d",NULL,0,13,55,NULL,NULL,49,0,0,NULL,NULL},
{"b13","d.b13",NULL,LOCAL,0,0,42,2,"d",NULL,0,13,56,NULL,NULL,49,0,0,NULL,NULL},
{"t13","d.t13",NULL,TUPLE,0,0,48,1,"d",NULL,2,0,57,args_42,NULL,0,0,0,NULL,NULL},
{"a14","d.a14",NULL,LOCAL,0,0,45,1,"d",NULL,0,14,58,NULL,NULL,48,0,0,NULL,NULL},
{"b14","d.b14",NULL,LOCAL,0,0,45,2,"d",NULL,0,14,59,NULL,NULL,48,0,0,NULL,NULL},
{"t14","d.t14",NULL,TUPLE,0,0,47,1,"d",NULL,2,0,60,args_45,NULL,0,0,0,NULL,NULL},
{"l15","d.l15",NULL,LOCAL,0,0,47,2,"d",NULL,0,15,61,NULL,NULL,47,0,0,NULL,NULL},
{"l14","d.l14",NULL,LET,0,0,48,2,"d",NULL,2,15,61,args_47,NULL,0,0,0,NULL,NULL},
{"l13","d.l13",NULL,LET,0,0,49,2,"d",NULL,2,14,61,args_48,NULL,0,0,0,NULL,NULL},
{"l12","d.l12",NULL,LET,0,0,50,2,"d",NULL,2,13,61,args_49,NULL,0,0,0,NULL,NULL},
{"l11","d.l11",NULL,LET,0,0,51,2,"d",NULL,2,12,61,args_50,NULL,0,0,0,NULL,NULL},
{"l10","d.l10",NULL,LET,0,0,52,2,"d",NULL,2,11,61,args_51,NULL,0,0,0,NULL,NULL},
{"l9","d.l9",NULL,LET,0,0,53,2,"d",NULL,2,10,61,args_52,NULL,0,0,0,NULL,NULL},
{"l8","d.l8",NULL,LET,0,0,54,2,"d",NULL,2,9,61,args_53,NULL,0,0,0,NULL,NULL},
{"l7","d.l7",NULL,LET,0,0,55,2,"d",NULL,2,8,61,args_54,NULL,0,0,0,NULL,NULL},
{"l6","d.l6",NULL,LET,0,0,56,2,"d",NULL,2,7,61,args_55,NULL,0,0,0,NULL,NULL},
{"l5","d.l5",NULL,LET,0,0,57,2,"d",NULL,2,6,61,args_56,NULL,0,0,0,NULL,NULL},
{"l4","d.l4",NULL,LET,0,0,58,2,"d",NULL,2,5,61,args_57,NULL,0,0,0,NULL,NULL},
{"l3","d.l3",NULL,LET,0,0,59,2,"d",NULL,2,4,61,args_58,NULL,0,0,0,NULL,NULL},
{"l2","d.l2",NULL,LET,0,0,60,2,"d",NULL,2,3,61,args_59,NULL,0,0,0,NULL,NULL},
{"l1","d.l1",NULL,LET,0,0,61,2,"d",NULL,2,2,61,args_60,NULL,0,0,0,NULL,NULL},
{"r","d.r",NULL,LET,0,0,0,0,"d",NULL,2,1,61,args_61,NULL,0,0,0,NULL,NULL},
};
static const image program={"c7a610594de53b0181832749ca3a1486c71aeac34169a54ad9792c30da8ef44f","\141\063\142\055\160\141\151\162","d","d.p",nodes,62,63,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,0,0,3,declared,1,choices,4,spoiled,0,{NULL,NULL},NULL,NULL,0,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[62]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,17,false)) return M1_INVALID;
if(!a1_release(r,&f,16,false)) return M1_INVALID;
if(!a1_bind(r,&f,61)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_release(r,&f,20,false)) return M1_INVALID;
if(!a1_release(r,&f,19,false)) return M1_INVALID;
if(!a1_bind(r,&f,60)) goto stop;
if(!a1_step(r,&f,7)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
if(!a1_step(r,&f,9)) goto stop;
if(!a1_release(r,&f,23,false)) return M1_INVALID;
if(!a1_release(r,&f,22,false)) return M1_INVALID;
if(!a1_bind(r,&f,59)) goto stop;
if(!a1_step(r,&f,10)) goto stop;
if(!a1_step(r,&f,11)) goto stop;
if(!a1_step(r,&f,12)) goto stop;
if(!a1_release(r,&f,26,false)) return M1_INVALID;
if(!a1_release(r,&f,25,false)) return M1_INVALID;
if(!a1_bind(r,&f,58)) goto stop;
if(!a1_step(r,&f,13)) goto stop;
if(!a1_step(r,&f,14)) goto stop;
if(!a1_step(r,&f,15)) goto stop;
if(!a1_release(r,&f,29,false)) return M1_INVALID;
if(!a1_release(r,&f,28,false)) return M1_INVALID;
if(!a1_bind(r,&f,57)) goto stop;
if(!a1_step(r,&f,16)) goto stop;
if(!a1_step(r,&f,17)) goto stop;
if(!a1_step(r,&f,18)) goto stop;
if(!a1_release(r,&f,32,false)) return M1_INVALID;
if(!a1_release(r,&f,31,false)) return M1_INVALID;
if(!a1_bind(r,&f,56)) goto stop;
if(!a1_step(r,&f,19)) goto stop;
if(!a1_step(r,&f,20)) goto stop;
if(!a1_step(r,&f,21)) goto stop;
if(!a1_release(r,&f,35,false)) return M1_INVALID;
if(!a1_release(r,&f,34,false)) return M1_INVALID;
if(!a1_bind(r,&f,55)) goto stop;
if(!a1_step(r,&f,22)) goto stop;
if(!a1_step(r,&f,23)) goto stop;
if(!a1_step(r,&f,24)) goto stop;
if(!a1_release(r,&f,38,false)) return M1_INVALID;
if(!a1_release(r,&f,37,false)) return M1_INVALID;
if(!a1_bind(r,&f,54)) goto stop;
if(!a1_step(r,&f,25)) goto stop;
if(!a1_step(r,&f,26)) goto stop;
if(!a1_step(r,&f,27)) goto stop;
if(!a1_release(r,&f,41,false)) return M1_INVALID;
if(!a1_release(r,&f,40,false)) return M1_INVALID;
if(!a1_bind(r,&f,53)) goto stop;
if(!a1_step(r,&f,28)) goto stop;
if(!a1_step(r,&f,29)) goto stop;
if(!a1_step(r,&f,30)) goto stop;
if(!a1_release(r,&f,44,false)) return M1_INVALID;
if(!a1_release(r,&f,43,false)) return M1_INVALID;
if(!a1_bind(r,&f,52)) goto stop;
if(!a1_step(r,&f,31)) goto stop;
if(!a1_step(r,&f,32)) goto stop;
if(!a1_step(r,&f,33)) goto stop;
if(!a1_release(r,&f,47,false)) return M1_INVALID;
if(!a1_release(r,&f,46,false)) return M1_INVALID;
if(!a1_bind(r,&f,51)) goto stop;
if(!a1_step(r,&f,34)) goto stop;
if(!a1_step(r,&f,35)) goto stop;
if(!a1_step(r,&f,36)) goto stop;
if(!a1_release(r,&f,50,false)) return M1_INVALID;
if(!a1_release(r,&f,49,false)) return M1_INVALID;
if(!a1_bind(r,&f,50)) goto stop;
if(!a1_step(r,&f,37)) goto stop;
if(!a1_step(r,&f,38)) goto stop;
if(!a1_step(r,&f,39)) goto stop;
if(!a1_release(r,&f,53,false)) return M1_INVALID;
if(!a1_release(r,&f,52,false)) return M1_INVALID;
if(!a1_bind(r,&f,49)) goto stop;
if(!a1_step(r,&f,40)) goto stop;
if(!a1_step(r,&f,41)) goto stop;
if(!a1_step(r,&f,42)) goto stop;
if(!a1_release(r,&f,56,false)) return M1_INVALID;
if(!a1_release(r,&f,55,false)) return M1_INVALID;
if(!a1_bind(r,&f,48)) goto stop;
if(!a1_step(r,&f,43)) goto stop;
if(!a1_step(r,&f,44)) goto stop;
if(!a1_step(r,&f,45)) goto stop;
if(!a1_release(r,&f,59,false)) return M1_INVALID;
if(!a1_release(r,&f,58,false)) return M1_INVALID;
if(!a1_bind(r,&f,47)) goto stop;
if(!a1_step(r,&f,46)) goto stop;
if(!a1_release(r,&f,15,false)) return M1_INVALID;
if(!a1_release(r,&f,14,false)) return M1_INVALID;
if(!a1_release(r,&f,13,false)) return M1_INVALID;
if(!a1_release(r,&f,12,false)) return M1_INVALID;
if(!a1_release(r,&f,11,false)) return M1_INVALID;
if(!a1_release(r,&f,10,false)) return M1_INVALID;
if(!a1_release(r,&f,9,false)) return M1_INVALID;
if(!a1_release(r,&f,8,false)) return M1_INVALID;
if(!a1_release(r,&f,7,false)) return M1_INVALID;
if(!a1_release(r,&f,6,false)) return M1_INVALID;
if(!a1_release(r,&f,5,false)) return M1_INVALID;
if(!a1_release(r,&f,4,false)) return M1_INVALID;
if(!a1_release(r,&f,3,false)) return M1_INVALID;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
if(!a1_move(r,&f,61)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=62;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source d.r":"empty d.r";
if(i==2) return read?"empty read source d.l1":"empty d.l1";
if(i==3) return read?"empty read source d.l2":"empty d.l2";
if(i==4) return read?"empty read source d.l3":"empty d.l3";
if(i==5) return read?"empty read source d.l4":"empty d.l4";
if(i==6) return read?"empty read source d.l5":"empty d.l5";
if(i==7) return read?"empty read source d.l6":"empty d.l6";
if(i==8) return read?"empty read source d.l7":"empty d.l7";
if(i==9) return read?"empty read source d.l8":"empty d.l8";
if(i==10) return read?"empty read source d.l9":"empty d.l9";
if(i==11) return read?"empty read source d.l10":"empty d.l10";
if(i==12) return read?"empty read source d.l11":"empty d.l11";
if(i==13) return read?"empty read source d.l12":"empty d.l12";
if(i==14) return read?"empty read source d.l13":"empty d.l13";
if(i==15) return read?"empty read source d.l14":"empty d.l14";
if(i==16) return read?"empty read source t1":"empty t1";
if(i==17) return read?"empty read source t2":"empty t2";
if(i==18) return read?"empty read source t3":"empty t3";
if(i==19) return read?"empty read source t4":"empty t4";
if(i==20) return read?"empty read source t5":"empty t5";
if(i==21) return read?"empty read source t6":"empty t6";
if(i==22) return read?"empty read source t7":"empty t7";
if(i==23) return read?"empty read source t8":"empty t8";
if(i==24) return read?"empty read source t9":"empty t9";
if(i==25) return read?"empty read source t10":"empty t10";
if(i==26) return read?"empty read source t11":"empty t11";
if(i==27) return read?"empty read source t12":"empty t12";
if(i==28) return read?"empty read source t13":"empty t13";
if(i==29) return read?"empty read source t14":"empty t14";
if(i==30) return read?"empty read source t15":"empty t15";
if(i==31) return read?"empty read source t16":"empty t16";
if(i==32) return read?"empty read source t17":"empty t17";
if(i==33) return read?"empty read source t18":"empty t18";
if(i==34) return read?"empty read source t19":"empty t19";
if(i==35) return read?"empty read source t20":"empty t20";
if(i==36) return read?"empty read source t21":"empty t21";
if(i==37) return read?"empty read source t22":"empty t22";
if(i==38) return read?"empty read source t23":"empty t23";
if(i==39) return read?"empty read source t24":"empty t24";
if(i==40) return read?"empty read source t25":"empty t25";
if(i==41) return read?"empty read source t26":"empty t26";
if(i==42) return read?"empty read source t27":"empty t27";
if(i==43) return read?"empty read source t28":"empty t28";
if(i==44) return read?"empty read source t29":"empty t29";
if(i==45) return read?"empty read source t30":"empty t30";
if(i==46) return read?"empty read source t31":"empty t31";
if(i==47) return read?"empty read source t32":"empty t32";
if(i==48) return read?"empty read source t33":"empty t33";
if(i==49) return read?"empty read source t34":"empty t34";
if(i==50) return read?"empty read source t35":"empty t35";
if(i==51) return read?"empty read source t36":"empty t36";
if(i==52) return read?"empty read source t37":"empty t37";
if(i==53) return read?"empty read source t38":"empty t38";
if(i==54) return read?"empty read source t39":"empty t39";
if(i==55) return read?"empty read source t40":"empty t40";
if(i==56) return read?"empty read source t41":"empty t41";
if(i==57) return read?"empty read source t42":"empty t42";
if(i==58) return read?"empty read source t43":"empty t43";
if(i==59) return read?"empty read source t44":"empty t44";
if(i==60) return read?"empty read source t45":"empty t45";
if(i==61) return read?"empty read source t46":"empty t46";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.r";
if(i==2) return "full destination d.l1";
if(i==3) return "full destination d.l2";
if(i==4) return "full destination d.l3";
if(i==5) return "full destination d.l4";
if(i==6) return "full destination d.l5";
if(i==7) return "full destination d.l6";
if(i==8) return "full destination d.l7";
if(i==9) return "full destination d.l8";
if(i==10) return "full destination d.l9";
if(i==11) return "full destination d.l10";
if(i==12) return "full destination d.l11";
if(i==13) return "full destination d.l12";
if(i==14) return "full destination d.l13";
if(i==15) return "full destination d.l14";
if(i==16) return "full destination t1";
if(i==17) return "full destination t2";
if(i==18) return "full destination t3";
if(i==19) return "full destination t4";
if(i==20) return "full destination t5";
if(i==21) return "full destination t6";
if(i==22) return "full destination t7";
if(i==23) return "full destination t8";
if(i==24) return "full destination t9";
if(i==25) return "full destination t10";
if(i==26) return "full destination t11";
if(i==27) return "full destination t12";
if(i==28) return "full destination t13";
if(i==29) return "full destination t14";
if(i==30) return "full destination t15";
if(i==31) return "full destination t16";
if(i==32) return "full destination t17";
if(i==33) return "full destination t18";
if(i==34) return "full destination t19";
if(i==35) return "full destination t20";
if(i==36) return "full destination t21";
if(i==37) return "full destination t22";
if(i==38) return "full destination t23";
if(i==39) return "full destination t24";
if(i==40) return "full destination t25";
if(i==41) return "full destination t26";
if(i==42) return "full destination t27";
if(i==43) return "full destination t28";
if(i==44) return "full destination t29";
if(i==45) return "full destination t30";
if(i==46) return "full destination t31";
if(i==47) return "full destination t32";
if(i==48) return "full destination t33";
if(i==49) return "full destination t34";
if(i==50) return "full destination t35";
if(i==51) return "full destination t36";
if(i==52) return "full destination t37";
if(i==53) return "full destination t38";
if(i==54) return "full destination t39";
if(i==55) return "full destination t40";
if(i==56) return "full destination t41";
if(i==57) return "full destination t42";
if(i==58) return "full destination t43";
if(i==59) return "full destination t44";
if(i==60) return "full destination t45";
if(i==61) return "full destination t46";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
} return a1_full(i); }
