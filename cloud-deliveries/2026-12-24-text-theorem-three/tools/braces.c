/* In the place of the runtime: functions that say how they are called and answer by a script. One script a line on stdin, one digit an answer:
   0 false, 1 true, 2 false with a fault, 3 false with a transport stop; for a1_select the digit less 1 is the number (0 is -1). */
#include <stdio.h>
#include <string.h>
#include TEXT
static char s[4096]; static size_t at;
static int next(void) { return s[at]>='0'?s[at++]-'0':1; }
static bool say(run *r,const char *f,size_t i) { printf("%s %zu;",f,i==SIZE_MAX?999999:i); int a=next(); if(a==2) r->fault="x"; if(a==3) r->transport_stop=true; return a==1; }
bool a1_step(run *r,activation *f,size_t i) { (void)f; return say(r,"step",i); }
bool a1_bind(run *r,activation *f,size_t i) { (void)f; return say(r,"bind",i); }
bool a1_enter(run *r,activation *f,size_t i) { (void)f; return say(r,"enter",i); }
bool a1_move(run *r,activation *f,size_t i) { (void)f; return say(r,"move",i); }
bool a1_release(run *r,activation *f,size_t i,bool c) { (void)f; return say(r,c?"clean":"release",i); }
bool a1_project(run *r) { return say(r,"project",0); }
void a1_abandon(run *r,activation *f) { (void)r; (void)f; printf("abandon;"); }
int a1_select(run *r,activation *f,size_t i) { (void)r; (void)f; printf("select %zu;",i); return next()-1; }
int main(void) { while(fgets(s,sizeof s,stdin)) { run r={0}; at=0; m1_status x=a1_root(&r); printf("%s\n",x==M1_DONE?"done":x==M1_INVALID?"invalid":"incomplete"); } }
