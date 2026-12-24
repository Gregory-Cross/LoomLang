#include "a1.h"
ticket loom_a1_tickets[12]={0};
uint64_t loom_a1_visits[13]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[1]={0};
producer loom_a1_positions[2]={0};
static const char *const formals_0[]={"d.p"};
static const char *const formals_1[]={"g.p","g.q"};
static const size_t args_3[]={1,2};
static const size_t args_6[]={4,5};
static const size_t args_9[]={7,8};
static const size_t args_10[]={6,9};
static const struct case_tag tags_10[]={{0,1},{0,0}};
static const pattern heads_10[]={{tags_10+0,1,2,"g.r0.a"},{tags_10+1,0,3,"g.r0.b"},{tags_10+1,0,2,"g.r1.c"},{tags_10+1,0,3,"g.r1.e"},{tags_10+1,0,0,NULL}};
static const size_t args_12[]={11};
static const size_t written[]={2,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const size_t ruled[]={10};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"x","d.x",NULL,LOCAL,0,0,3,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"y","d.y","y",LITERAL,0,0,3,2,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"root","d.root",NULL,CALL,0,0,0,0,"d","g",2,0,3,args_3,formals_1,0,0,0,NULL,NULL},
{"a","g.a",NULL,LOCAL,0,0,6,1,"g",NULL,0,2,4,NULL,NULL,10,0,0,NULL,NULL},
{"b","g.b",NULL,LOCAL,0,0,6,2,"g",NULL,0,3,5,NULL,NULL,10,0,0,NULL,NULL},
{"first","g.first",NULL,TUPLE,0,0,10,1,"g",NULL,2,0,6,args_6,NULL,0,0,0,NULL,NULL},
{"c","g.c",NULL,LOCAL,0,0,9,1,"g",NULL,0,2,4,NULL,NULL,10,0,0,NULL,NULL},
{"e","g.e",NULL,LOCAL,0,0,9,2,"g",NULL,0,3,5,NULL,NULL,10,0,0,NULL,NULL},
{"second","g.second",NULL,TUPLE,0,0,10,2,"g",NULL,2,0,6,args_9,NULL,0,0,0,NULL,NULL},
{"rules.","g.rules.",NULL,RULES,0,0,0,0,"g",NULL,2,0,6,args_10,NULL,0,2,2,NULL,heads_10},
{"a","h.a",NULL,LOCAL,0,0,12,1,"h",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"root","h.root",NULL,CALL,0,0,0,0,"h","d",1,0,2,args_12,formals_0,0,0,0,NULL,NULL},
};
static const image program={"e3d96a2994336228427f7dff9f2f5b0f1d16950005631f775d6b7ce6561d19f0","\141\064\055\160\141\151\162","d","d.p",nodes,13,12,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,1,2,written,1,0,4,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,NULL,0,NULL,ruled,1};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static bool definition_0(run *,activation *,size_t,cell *);
static bool definition_1(run *,activation *,size_t,cell *);
static bool definition_2(run *,activation *,size_t,cell *);
static __attribute__((noinline,unused)) bool group_0(run *r,activation *caller,size_t call,cell *given) {
cell pass[2];
a1_carry(r,call,given,pass,2);
do {
if(call==3) { if(!definition_1(r,caller,3,pass)) return false; }
else if(call==12) { if(!definition_0(r,caller,12,pass)) return false; }
else return a1_lost(r);
} while((call=r->handed));
return true; }
static __attribute__((noinline,unused)) bool definition_1(run *r,activation *caller,size_t call,cell *pass) {
cell frame[7]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
int b;
if(!a1_receive(r,&f,0,pass+0)) return false;
if(!a1_receive(r,&f,1,pass+1)) return false;
a1_close(r,&f);
b=a1_match(r,&f,10); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_release(r,&f,5,false)) return false;
if(!a1_release(r,&f,4,false)) return false;
if(!a1_release(r,&f,3,false)) return false;
if(!a1_release(r,&f,2,false)) return false;
} else if(b==1) {
if(!a1_step(r,&f,7)) goto stop;
if(!a1_step(r,&f,8)) goto stop;
if(!a1_step(r,&f,9)) goto stop;
if(!a1_release(r,&f,5,false)) return false;
if(!a1_release(r,&f,4,false)) return false;
if(!a1_release(r,&f,3,false)) return false;
if(!a1_release(r,&f,2,false)) return false;
}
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
static __attribute__((noinline,unused)) bool definition_0(run *r,activation *caller,size_t call,cell *pass) {
cell frame[4]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
if(!a1_open(r,&f,3)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_tail(r,&f,3)) goto stop;
if(!a1_release(r,&f,0,false)) return false;
if(!a1_hand(r,&f,3,pass)) goto stop;
return true;
stop:
if(r->fault) return false;
for(size_t i=4;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[4]={0}; activation f={.cells=frame};
if(!a1_step(r,&f,0)) goto stop;
if(!a1_open(r,&f,3)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
{ cell pass[2]={frame[1],frame[2]};
frame[1]=(cell){0};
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
static __attribute__((noinline,unused)) bool definition_2(run *r,activation *caller,size_t call,cell *pass) {
cell frame[3]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
if(!a1_open(r,&f,12)) goto stop;
if(!a1_step(r,&f,11)) goto stop;
if(!a1_tail(r,&f,12)) goto stop;
if(!a1_release(r,&f,0,false)) return false;
if(!a1_hand(r,&f,12,pass)) goto stop;
return true;
stop:
if(r->fault) return false;
for(size_t i=3;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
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
if(i==0) return read?"empty read source g.p":"empty g.p";
if(i==1) return read?"empty read source g.q":"empty g.q";
if(i==2) return read?"empty read source g.cell.2":"empty g.cell.2";
if(i==3) return read?"empty read source g.cell.3":"empty g.cell.3";
if(i==4) return read?"empty read source g.t1":"empty g.t1";
if(i==5) return read?"empty read source g.t2":"empty g.t2";
if(i==6) return read?"empty read source g.t3":"empty g.t3";
break;
case 12:
if(i==0) return read?"empty read source d.p":"empty d.p";
if(i==1) return read?"empty read source d.t1":"empty d.t1";
if(i==2) return read?"empty read source d.t2":"empty d.t2";
if(i==3) return read?"empty read source d.t3":"empty d.t3";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 3:
if(i==0) return "full destination g.p";
if(i==1) return "full destination g.q";
if(i==2) return "full destination g.cell.2";
if(i==3) return "full destination g.cell.3";
if(i==4) return "full destination g.t1";
if(i==5) return "full destination g.t2";
if(i==6) return "full destination g.t3";
break;
case 12:
if(i==0) return "full destination d.p";
if(i==1) return "full destination d.t1";
if(i==2) return "full destination d.t2";
if(i==3) return "full destination d.t3";
break;
} return a1_full(i); }
