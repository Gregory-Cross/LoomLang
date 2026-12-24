#include "a1.h"
ticket loom_a1_tickets[7]={0};
uint64_t loom_a1_visits[7]={0};
cell loom_a1_projection={0};
argument_set loom_a1_sets[2]={0};
producer loom_a1_positions[2]={0};
static const char *const formals_1[]={"g.p"};
static const char *const formals_2[]={"h.p"};
static const size_t args_2[]={1};
static const size_t args_4[]={3};
static const size_t written[]={6,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"a","d.a",NULL,LOCAL,0,0,2,1,"d",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"r","d.r",NULL,CALL,0,0,0,0,"d","g",1,0,2,args_2,formals_1,0,0,0,NULL,NULL},
{"a","g.a",NULL,LOCAL,0,0,4,1,"g",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"r","g.r",NULL,CALL,0,0,0,0,"g","h",1,0,2,args_4,formals_2,0,0,0,NULL,NULL},
{"r","h.r",NULL,LOCAL,0,0,0,0,"h",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
{"r","u.r","one",LITERAL,0,0,0,0,"u",NULL,0,0,1,NULL,NULL,0,0,0,NULL,NULL},
};
static const image program={"faa2eeeec29aa75f6cfb385087584b4408d08fd7e596cfcbefd12c22726bc9d3","\141\064\055\160\141\151\162","d","d.p",nodes,7,7,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,loom_a1_sets,loom_a1_positions,2,2,written,1,0,4,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,NULL,0,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static bool definition_1(run *,activation *,size_t,cell *);
static bool definition_2(run *,activation *,size_t,cell *);
static bool definition_3(run *,activation *,size_t,cell *);
static __attribute__((noinline,unused)) bool group_1(run *r,activation *caller,size_t call,cell *given) {
cell pass[1];
a1_carry(r,call,given,pass,1);
do {
if(call==2) { if(!definition_1(r,caller,2,pass)) return false; }
else if(call==4) { if(!definition_2(r,caller,4,pass)) return false; }
else return a1_lost(r);
} while((call=r->handed));
return true; }
static __attribute__((noinline,unused)) bool definition_3(run *r,activation *caller,size_t call,cell *pass) {
cell frame[2]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
if(!a1_step(r,&f,6)) goto stop;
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
cell frame[2]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
if(!a1_step(r,&f,5)) goto stop;
if(!a1_return(r,&f,1)) goto stop;
if(!a1_release(r,&f,0,false)) return false;
return true;
stop:
if(r->fault) return false;
for(size_t i=2;i-->0;) if(!a1_release(r,&f,i,true)) return false;
a1_abandon(r,&f);
return false;
}
static __attribute__((noinline,unused)) bool definition_1(run *r,activation *caller,size_t call,cell *pass) {
cell frame[3]={0};
activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};
if(!a1_receive(r,&f,0,pass+0)) return false;
a1_close(r,&f);
if(!a1_open(r,&f,4)) goto stop;
if(!a1_step(r,&f,3)) goto stop;
if(!a1_tail(r,&f,4)) goto stop;
if(!a1_release(r,&f,0,false)) return false;
if(!a1_hand(r,&f,4,pass)) goto stop;
return true;
stop:
if(r->fault) return false;
for(size_t i=3;i-->0;) if(!a1_release(r,&f,i,true)) return false;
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
if(!group_1(r,&f,2,pass)) goto stop; }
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
if(i==0) return read?"empty read source g.p":"empty g.p";
if(i==1) return read?"empty read source g.t1":"empty g.t1";
if(i==2) return read?"empty read source g.t2":"empty g.t2";
break;
case 4:
if(i==0) return read?"empty read source h.p":"empty h.p";
if(i==1) return read?"empty read source h.t1":"empty h.t1";
break;
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
case 2:
if(i==0) return "full destination g.p";
if(i==1) return "full destination g.t1";
if(i==2) return "full destination g.t2";
break;
case 4:
if(i==0) return "full destination h.p";
if(i==1) return "full destination h.t1";
break;
} return a1_full(i); }
