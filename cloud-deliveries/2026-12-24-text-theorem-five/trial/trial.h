/* put behind #include "a1.h" in program.c: every call of the text goes through the harness */
#ifndef TRIAL_H
#define TRIAL_H
bool t_step(run *,activation *,size_t,bool);
bool t_receive(run *,activation *,size_t,const cell *);
void t_close(run *,activation *);
bool t_open(run *,activation *,size_t);
bool t_return(run *,activation *,size_t);
bool t_jump(run *,activation *,size_t);
bool t_release(run *,activation *,size_t,bool);
void t_abandon(run *,activation *);
bool t_bind(run *,activation *,size_t);
bool t_move(run *,activation *,size_t);
bool t_enter(run *,activation *,size_t);
int t_select(run *,activation *,size_t);
int t_match(run *,activation *,size_t);
#ifdef LOOM_A4
bool t_hand(run *,activation *,size_t,cell *);
void t_carry(const run *,size_t,const cell *,cell *,size_t);
bool t_lost(run *);
#endif
#ifndef TRIAL_SELF
#define a1_step(r,f,i) t_step(r,f,i,false)
#define a1_tail(r,f,i) t_step(r,f,i,true)
#define a1_receive(r,f,j,p) t_receive(r,f,j,p)
#define a1_close(r,f) t_close(r,f)
#define a1_open(r,f,i) t_open(r,f,i)
#define a1_return(r,f,i) t_return(r,f,i)
#define a1_jump(r,f,i) t_jump(r,f,i)
#define a1_release(r,f,i,c) t_release(r,f,i,c)
#define a1_abandon(r,f) t_abandon(r,f)
#define a1_bind(r,f,i) t_bind(r,f,i)
#define a1_move(r,f,i) t_move(r,f,i)
#define a1_enter(r,f,i) t_enter(r,f,i)
#define a1_select(r,f,i) t_select(r,f,i)
#define a1_match(r,f,i) t_match(r,f,i)
#define a1_hand(r,f,i,p) t_hand(r,f,i,p)
#define a1_carry(r,c,g,p,n) t_carry(r,c,g,p,n)
#define a1_lost(r) t_lost(r)
#endif
#endif
