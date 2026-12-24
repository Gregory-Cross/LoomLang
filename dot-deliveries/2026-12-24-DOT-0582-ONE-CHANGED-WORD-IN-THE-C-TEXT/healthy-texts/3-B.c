#include "a1.h"
ticket loom_a1_tickets[6]={0};
uint64_t loom_a1_visits[9]={0};
cell loom_a1_projection={0};
open_subject loom_a1_subjects[1]={0};
static const size_t args_2[]={1};
static const size_t args_6[]={4,5};
static const size_t args_8[]={2,3,6,7};
static const arm arms_8[]={{0,1,"d.root.b0"},{1,1,"d.root.b1"}};
static const size_t written[]={5,7,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"x","d.x",NULL,LOCAL,0,0,2,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"subject","d.subject",NULL,CASE,0,0,8,1,"d",NULL,1,0,3,args_2,NULL,0,0,1,NULL,NULL},
{"a","d.a",NULL,LOCAL,0,0,8,2,"d",NULL,0,1,4,NULL,NULL,8,0,0,NULL,NULL},
{"b","d.b",NULL,LOCAL,0,0,6,1,"d",NULL,0,1,2,NULL,NULL,8,0,0,NULL,NULL},
{"y","d.y","y",LITERAL,0,0,6,2,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"bb","d.bb",NULL,TUPLE,0,0,8,3,"d",NULL,2,0,4,args_6,NULL,0,0,0,NULL,NULL},
{"other","d.other","zero",LITERAL,0,0,8,4,"d",NULL,0,0,4,NULL,NULL,0,0,0,NULL,NULL},
{"root","d.root",NULL,ANALYSIS,0,0,0,0,"d",NULL,4,0,4,args_8,NULL,0,0,2,arms_8,NULL},
};
static const image program={"87327b4a891d02200ab34b8b599e6e6516198e13849ae0c740402127ec749db2","\141\063\142\055\160\141\151\162","d","d.p",nodes,9,6,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,2,0,3,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,loom_a1_subjects,1,NULL,NULL,0};
const image *a1_image(void) { return &program; }
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {
volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[5]={0}; activation f={.cells=frame};
int b;
if(!a1_step(r,&f,0)) goto stop;
if(!a1_enter(r,&f,8)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
if(!a1_step(r,&f,2)) goto stop;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
b=a1_select(r,&f,8); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,3)) goto stop;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
} else if(b==1) {
if(!a1_step(r,&f,4)) goto stop;
if(!a1_step(r,&f,5)) goto stop;
if(!a1_step(r,&f,6)) goto stop;
if(!a1_release(r,&f,3,false)) return M1_INVALID;
if(!a1_release(r,&f,2,false)) return M1_INVALID;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
} else if(b==2) {
if(!a1_step(r,&f,7)) goto stop;
}
if(!a1_move(r,&f,4)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop:
if(r->fault) return M1_INVALID;
for(size_t i=5;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }
const char *a1_empty(size_t i,bool read) {
if(i==0) return read?"empty read source root":"empty root";
if(i==1) return read?"empty read source d.cell.1":"empty d.cell.1";
if(i==2) return read?"empty read source t1":"empty t1";
if(i==3) return read?"empty read source t2":"empty t2";
if(i==4) return read?"empty read source t3":"empty t3";
return read?"empty read source projection":"empty projection"; }
const char *a1_full(size_t i) {
if(i==0) return "full destination root";
if(i==1) return "full destination d.cell.1";
if(i==2) return "full destination t1";
if(i==3) return "full destination t2";
if(i==4) return "full destination t3";
return "full destination projection"; }
const char *a1_cell_name(size_t call,size_t i,bool read) {
if(i==SIZE_MAX) return a1_empty(i,read);
switch(call) {
} return a1_empty(i,read); }
const char *a1_cell_full(size_t call,size_t i) {
if(i==SIZE_MAX) return a1_full(i);
switch(call) {
} return a1_full(i); }
