#include "a1.h"
ticket loom_a1_tickets[30]={0};
uint64_t loom_a1_visits[42]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[2]={0};
producer loom_a1_positions[4]={0};
open_subject loom_a1_subjects[1]={0};
static const char *const formals_1[]={"f.n","f.s"};
static const char *const formals_2[]={"g.x","g.y"};
static const size_t args_3[]={1,2};
static const size_t args_8[]={6,7};
static const size_t args_9[]={4,5,8};
static const size_t args_12[]={10,11};
static const size_t args_14[]={13};
static const size_t args_15[]={12,14};
static const size_t args_16[]={9,15};
static const size_t args_17[]={3,16};
static const size_t args_20[]={18,19};
static const size_t args_23[]={21,22};
static const size_t args_26[]={24,25};
static const size_t args_27[]={23,26};
static const size_t args_29[]={20,27,28};
static const arm arms_29[]={{2,2,"f.an.b0"}};
static const size_t args_31[]={30};
static const size_t args_35[]={33,34};
static const size_t args_37[]={35,36};
static const size_t args_39[]={32,37,38};
static const arm arms_39[]={{1,3,"g.an.b0"}};
static const size_t args_40[]={31,39};
static const size_t written[]={2,11,19,22,0};
static const m1_choice declared[]={{"a","2"},{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{"a","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const size_t first[]={0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,33,35,36,37,38,39,40,41};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"p1","d.p1",NULL,LOCAL,0,0,3,1,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"z1","d.z1","z",LITERAL,0,0,3,2,"d",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"cf","d.cf",NULL,CALL,0,0,17,1,"d","f",2,0,5,args_3,formals_1,0,0,0,NULL,NULL},
{"a1","d.a1",NULL,LOCAL,0,0,9,1,"d",NULL,0,1,6,NULL,NULL,17,0,0,NULL,NULL},
{"p2","d.p2",NULL,LOCAL,0,0,9,2,"d",NULL,0,0,7,NULL,NULL,0,0,0,NULL,NULL},
{"a2","d.a2",NULL,LOCAL,0,0,8,1,"d",NULL,0,1,8,NULL,NULL,17,0,0,NULL,NULL},
{"p3","d.p3",NULL,LOCAL,0,0,8,2,"d",NULL,0,0,9,NULL,NULL,0,0,0,NULL,NULL},
{"cg","d.cg",NULL,CALL,0,0,9,3,"d","g",2,0,10,args_8,formals_2,0,0,0,NULL,NULL},
{"t","d.t",NULL,TUPLE,0,0,16,1,"d",NULL,3,0,11,args_9,NULL,0,0,0,NULL,NULL},
{"t1","d.t1",NULL,LOCAL,0,0,12,1,"d",NULL,0,2,12,NULL,NULL,16,0,0,NULL,NULL},
{"ix","d.ix","two",LITERAL,0,0,12,2,"d",NULL,0,0,13,NULL,NULL,0,0,0,NULL,NULL},
{"ge","d.ge",NULL,GET,0,0,15,1,"d",NULL,2,0,14,args_12,NULL,0,0,0,NULL,NULL},
{"t2","d.t2",NULL,LOCAL,0,0,14,1,"d",NULL,0,2,15,NULL,NULL,16,0,0,NULL,NULL},
{"le","d.le",NULL,LENGTH,0,0,15,2,"d",NULL,1,0,16,args_14,NULL,0,0,0,NULL,NULL},
{"cmp","d.cmp",NULL,COMPARE,0,0,16,2,"d",NULL,2,0,17,args_15,NULL,0,0,0,NULL,NULL},
{"lt","d.lt",NULL,LET,0,0,17,2,"d",NULL,2,2,17,args_16,NULL,0,0,0,NULL,NULL},
{"la","d.la",NULL,LET,0,0,0,0,"d",NULL,2,1,17,args_17,NULL,0,0,0,NULL,NULL},
{"n1","f.n1",NULL,LOCAL,0,0,20,1,"f",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"z","f.z","z",LITERAL,0,0,20,2,"f",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"c","f.c",NULL,COMPARE,0,0,29,1,"f",NULL,2,0,5,args_20,NULL,0,0,0,NULL,NULL},
{"n2","f.n2",NULL,LOCAL,0,0,23,1,"f",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"o","f.o","one",LITERAL,0,0,23,2,"f",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"less","f.less",NULL,SUB,0,0,27,1,"f",NULL,2,0,5,args_23,NULL,0,0,0,NULL,NULL},
{"s2","f.s2",NULL,LOCAL,0,0,26,1,"f",NULL,0,1,6,NULL,NULL,0,0,0,NULL,NULL},
{"n3","f.n3",NULL,LOCAL,0,0,26,2,"f",NULL,0,0,7,NULL,NULL,0,0,0,NULL,NULL},
{"more","f.more",NULL,ADD,0,0,27,2,"f",NULL,2,0,8,args_26,NULL,0,0,0,NULL,NULL},
{"again","f.again",NULL,CALL,0,0,29,2,"f","f",2,0,9,args_27,formals_1,0,0,0,NULL,NULL},
{"s1","f.s1",NULL,LOCAL,0,0,29,3,"f",NULL,0,1,9,NULL,NULL,0,0,0,NULL,NULL},
{"an","f.an",NULL,ANALYSIS,0,0,0,0,"f",NULL,3,0,9,args_29,NULL,0,1,1,arms_29,NULL},
{"x1","g.x1",NULL,LOCAL,0,0,31,1,"g",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"q","g.q",NULL,CASE,0,0,40,1,"g",NULL,1,0,5,args_31,NULL,0,3,1,NULL,NULL},
{"q1","g.q1",NULL,LOCAL,0,0,39,1,"g",NULL,0,2,6,NULL,NULL,40,0,0,NULL,NULL},
{"b","g.b",NULL,LOCAL,0,0,35,1,"g",NULL,0,3,6,NULL,NULL,39,0,0,NULL,NULL},
{"b","g.b",NULL,LOCAL,0,0,35,2,"g",NULL,0,3,7,NULL,NULL,39,0,0,NULL,NULL},
{"ad","g.ad",NULL,ADD,0,0,37,1,"g",NULL,2,0,8,args_35,NULL,0,0,0,NULL,NULL},
{"y1","g.y1",NULL,LOCAL,0,0,37,2,"g",NULL,0,1,9,NULL,NULL,0,0,0,NULL,NULL},
{"su","g.su",NULL,SUB,0,0,39,2,"g",NULL,2,0,10,args_37,NULL,0,0,0,NULL,NULL},
{"x2","g.x2",NULL,LOCAL,0,0,39,3,"g",NULL,0,0,10,NULL,NULL,0,0,0,NULL,NULL},
{"an","g.an",NULL,ANALYSIS,0,0,40,2,"g",NULL,3,0,10,args_39,NULL,0,3,1,arms_39,NULL},
{"lq","g.lq",NULL,LET,0,0,0,0,"g",NULL,2,2,10,args_40,NULL,0,0,0,NULL,NULL},
{"u","h.u",NULL,LOCAL,0,0,0,0,"h",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
};
static const image program={"18c97f74ff92891bd97154b4a7ca7a83d5442c94ad15529db7703baf34878f99","\141\063\142\055\160\141\151\162","d","d.p",nodes,42,30,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,2,4,written,4,0,3,declared,1,choices,4,spoiled,0,{NULL,NULL},first,loom_a1_subjects,1,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static bool definition_1(run *,activation *,size_t,cell *);
static bool definition_2(run *,activation *,size_t,cell *);
static bool definition_3(run *,activation *,size_t,cell *);
static __attribute__((noinline,unused)) bool definition_3(run *r,activation *caller,size_t call,cell *pass) {
cell frame[2]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
if(!a1_step(r,&f,41)) goto stop;
if(!a1_return(r,&f,1)) goto stop;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=2;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline,unused)) bool definition_2(run *r,activation *caller,size_t call,cell *pass) {
cell frame[11]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
int b;
if(!a1_receive(r,&f,0,pass+0)) return false;
if(!a1_receive(r,&f,1,pass+1)) return false;
a1_close(r,&f);
if(!a1_step(r,&f,30)) goto stop;
if(!a1_step(r,&f,31)) goto stop;
if(!a1_release(r,&f,4,false)) return false;
if(!a1_bind(r,&f,40)) goto stop;
if(!a1_enter(r,&f,39)) goto stop;
if(!a1_step(r,&f,32)) goto stop;
b=a1_select(r,&f,39); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,33)) goto stop;
if(!a1_step(r,&f,34)) goto stop;
if(!a1_step(r,&f,35)) goto stop;
if(!a1_release(r,&f,7,false)) return false;
if(!a1_release(r,&f,6,false)) return false;
if(!a1_step(r,&f,36)) goto stop;
if(!a1_step(r,&f,37)) goto stop;
if(!a1_release(r,&f,9,false)) return false;
if(!a1_release(r,&f,8,false)) return false;
if(!a1_release(r,&f,3,false)) return false;
} else if(b==1) {
if(!a1_step(r,&f,38)) goto stop;
}
if(!a1_release(r,&f,2,false)) return false;
if(!a1_return(r,&f,10)) goto stop;
if(!a1_release(r,&f,1,false)) return false;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=11;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline,unused)) bool definition_1(run *r,activation *caller,size_t call,cell *pass) {
cell frame[10]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
int b;
if(!a1_receive(r,&f,0,pass+0)) return false;
if(!a1_receive(r,&f,1,pass+1)) return false;
a1_close(r,&f);
body:
if(!a1_enter(r,&f,29)) goto stop;
if(!a1_step(r,&f,18)) goto stop;
if(!a1_step(r,&f,19)) goto stop;
if(!a1_step(r,&f,20)) goto stop;
if(!a1_release(r,&f,4,false)) return false;
if(!a1_release(r,&f,3,false)) return false;
b=a1_select(r,&f,29); if(b<0) goto stop;
if(b==0) {
if(!a1_open(r,&f,27)) goto stop;
if(!a1_step(r,&f,21)) goto stop;
if(!a1_step(r,&f,22)) goto stop;
if(!a1_step(r,&f,23)) goto stop;
if(!a1_release(r,&f,4,false)) return false;
if(!a1_release(r,&f,3,false)) return false;
if(!a1_step(r,&f,24)) goto stop;
if(!a1_step(r,&f,25)) goto stop;
if(!a1_step(r,&f,26)) goto stop;
if(!a1_release(r,&f,7,false)) return false;
if(!a1_release(r,&f,6,false)) return false;
if(!a1_tail(r,&f,27)) goto stop;
if(!a1_release(r,&f,2,false)) return false;
if(!a1_release(r,&f,1,false)) return false;
if(!a1_release(r,&f,0,false)) return false;
if(!a1_jump(r,&f,27)) goto stop;
goto body;
} else if(b==1) {
if(!a1_step(r,&f,28)) goto stop;
}
if(!a1_return(r,&f,9)) goto stop;
if(!a1_release(r,&f,1,false)) return false;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=10;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[18]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_open(r,&f,3)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
{ cell pass[2]={frame[3],frame[4]};
frame[3]=(cell){0};
frame[4]=(cell){0};
A1_GUARD(stack_call,fill();)
if(!definition_1(r,&f,3,pass)) goto stop; }
if(!a1_bind(r,&f,17)) goto stop;
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_open(r,&f,8)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_step(r,&f,7)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
{ cell pass[2]={frame[8],frame[9]};
frame[8]=(cell){0};
frame[9]=(cell){0};
A1_GUARD(stack_call,fill();)
if(!definition_2(r,&f,8,pass)) goto stop; }
if(!a1_step(r,&f,9)) goto stop;
if(!a1_release(r,&f,10,false)) return M1_INVALID;
if(!a1_release(r,&f,7,false)) return M1_INVALID;
if(!a1_release(r,&f,6,false)) return M1_INVALID;
if(!a1_bind(r,&f,16)) goto stop;
if(!a1_step(r,&f,10)) goto stop;
if(!a1_step(r,&f,11)) goto stop;
if(!a1_step(r,&f,12)) goto stop;
if(!a1_release(r,&f,13,false)) return M1_INVALID;
if(!a1_release(r,&f,12,false)) return M1_INVALID;
if(!a1_step(r,&f,13)) goto stop;
if(!a1_step(r,&f,14)) goto stop;
if(!a1_release(r,&f,15,false)) return M1_INVALID;
if(!a1_step(r,&f,15)) goto stop;
if(!a1_release(r,&f,16,false)) return M1_INVALID;
if(!a1_release(r,&f,14,false)) return M1_INVALID;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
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
if(i==1) return read?"empty read source d.la":"empty d.la";
if(i==2) return read?"empty read source d.lt":"empty d.lt";
if(i==3) return read?"empty read source t1":"empty t1";
if(i==4) return read?"empty read source t2":"empty t2";
if(i==5) return read?"empty read source t3":"empty t3";
if(i==6) return read?"empty read source t4":"empty t4";
if(i==7) return read?"empty read source t5":"empty t5";
if(i==8) return read?"empty read source t6":"empty t6";
if(i==9) return read?"empty read source t7":"empty t7";
if(i==10) return read?"empty read source t8":"empty t8";
if(i==11) return read?"empty read source t9":"empty t9";
if(i==12) return read?"empty read source t10":"empty t10";
if(i==13) return read?"empty read source t11":"empty t11";
if(i==14) return read?"empty read source t12":"empty t12";
if(i==15) return read?"empty read source t13":"empty t13";
if(i==16) return read?"empty read source t14":"empty t14";
if(i==17) return read?"empty read source t15":"empty t15";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.la";
if(i==2) return "full destination d.lt";
if(i==3) return "full destination t1";
if(i==4) return "full destination t2";
if(i==5) return "full destination t3";
if(i==6) return "full destination t4";
if(i==7) return "full destination t5";
if(i==8) return "full destination t6";
if(i==9) return "full destination t7";
if(i==10) return "full destination t8";
if(i==11) return "full destination t9";
if(i==12) return "full destination t10";
if(i==13) return "full destination t11";
if(i==14) return "full destination t12";
if(i==15) return "full destination t13";
if(i==16) return "full destination t14";
if(i==17) return "full destination t15";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
case 3:
case 27:
if(i==0) return read?"empty read source f.n":"empty f.n";
if(i==1) return read?"empty read source f.s":"empty f.s";
if(i==2) return read?"empty read source f.an.b0":"empty f.an.b0";
if(i==3) return read?"empty read source f.t1":"empty f.t1";
if(i==4) return read?"empty read source f.t2":"empty f.t2";
if(i==5) return read?"empty read source f.t3":"empty f.t3";
if(i==6) return read?"empty read source f.t4":"empty f.t4";
if(i==7) return read?"empty read source f.t5":"empty f.t5";
if(i==8) return read?"empty read source f.t6":"empty f.t6";
if(i==9) return read?"empty read source f.t7":"empty f.t7";
break;
case 8:
if(i==0) return read?"empty read source g.x":"empty g.x";
if(i==1) return read?"empty read source g.y":"empty g.y";
if(i==2) return read?"empty read source g.lq":"empty g.lq";
if(i==3) return read?"empty read source g.an.b0":"empty g.an.b0";
if(i==4) return read?"empty read source g.t1":"empty g.t1";
if(i==5) return read?"empty read source g.t2":"empty g.t2";
if(i==6) return read?"empty read source g.t3":"empty g.t3";
if(i==7) return read?"empty read source g.t4":"empty g.t4";
if(i==8) return read?"empty read source g.t5":"empty g.t5";
if(i==9) return read?"empty read source g.t6":"empty g.t6";
if(i==10) return read?"empty read source g.t7":"empty g.t7";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 3:
case 27:
if(i==0) return "full destination f.n";
if(i==1) return "full destination f.s";
if(i==2) return "full destination f.an.b0";
if(i==3) return "full destination f.t1";
if(i==4) return "full destination f.t2";
if(i==5) return "full destination f.t3";
if(i==6) return "full destination f.t4";
if(i==7) return "full destination f.t5";
if(i==8) return "full destination f.t6";
if(i==9) return "full destination f.t7";
break;
case 8:
if(i==0) return "full destination g.x";
if(i==1) return "full destination g.y";
if(i==2) return "full destination g.lq";
if(i==3) return "full destination g.an.b0";
if(i==4) return "full destination g.t1";
if(i==5) return "full destination g.t2";
if(i==6) return "full destination g.t3";
if(i==7) return "full destination g.t4";
if(i==8) return "full destination g.t5";
if(i==9) return "full destination g.t6";
if(i==10) return "full destination g.t7";
break;
} return a1_full(i); }
