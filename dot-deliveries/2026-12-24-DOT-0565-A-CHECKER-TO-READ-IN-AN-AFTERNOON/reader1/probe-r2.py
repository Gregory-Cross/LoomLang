"""Construct independent minimal image and coherent arm-name substitution."""
import pathlib,sys,json,hashlib
P=pathlib.Path; q=P('q0565'); sys.path.insert(0,str(q/'delivery'))
import checker
assert hashlib.sha256(P(checker.__file__).read_bytes()).hexdigest()=='58f8d1c7936c24acf34e37490ab6c4451223885951d0739e6ec282d164c1627a'
def E(x):
 if isinstance(x,list):return ('L%d:'%len(x)).encode()+b''.join(E(z) for z in x)
 if not isinstance(x,bytes):x=str(x).encode()
 return ('A%d:'%len(x)).encode()+x
d={'batch':'reader565','start':'branch-name','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'declarations':[],'grant':{'W':100,'C':100},'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'pool':{'x':['case','option',2,1,'v'],'v':7,'z':0},'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'r':['case_of','s','option',[[1,'a']],'b'],'s':['local','d.p'],'a':['local','d.r.b0'],'b':['literal','z']}}}},'selection':['d','a',1]}
tree=['P',0,[['d',['p'],['root',0],[['r',['case_of',1,'option',[[1,2]],[3]]],['s',['local','param',0]],['a',['local','arm',0,0]],['b',['literal','z']]]]]]
rec=['P2-2',E(tree),[],[[0,3,'z']],[['z',['natural',0]]],'a3b-pair','B',[['canonical','K0'],['hash','H0'],['profile','a3b-pair']],['A','M'],[['h','x']]]
subject=hashlib.sha256(E(rec)).hexdigest()
s='''#include "a1.h"
ticket loom_a1_tickets[5]={0};
uint64_t loom_a1_visits[5]={0};
cell loom_a1_projection={0};
open_subject loom_a1_subjects[1]={0};
static const size_t args_4[]={1,2,3};
static const arm arms_4[]={{1,1,"d.r.b0"}};
static const size_t written[]={3,0};
static const m1_choice declared[]={{NULL,NULL}};
static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};
static const char *const spoiled[]={NULL};
static const node nodes[]={
{"entry","d.entry",NULL,ENTRY,0,0,0,0,"d",NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL},
{"s","d.s",NULL,LOCAL,0,0,4,1,"d",NULL,0,0,2,NULL,NULL,0,0,0,NULL,NULL},
{"a","d.a",NULL,LOCAL,0,0,4,2,"d",NULL,0,1,3,NULL,NULL,4,0,0,NULL,NULL},
{"b","d.b","z",LITERAL,0,0,4,3,"d",NULL,0,0,3,NULL,NULL,0,0,0,NULL,NULL},
{"r","d.r",NULL,ANALYSIS,0,0,0,0,"d",NULL,3,0,3,args_4,NULL,0,0,0,arms_4,NULL},
};
static const image program={"SUBJECT","a3b-pair","d","d.p",nodes,5,5,loom_a1_tickets,loom_a1_visits,&loom_a1_projection,NULL,NULL,0,0,written,1,0,3,declared,0,choices,3,spoiled,0,{NULL,NULL},NULL,loom_a1_subjects,1,NULL,NULL,0};
const image *a1_image(void) {return &program;}
A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5;})
static __attribute__((noinline)) m1_status root(run *r) {
cell frame[4]={0};activation f={.cells=frame};
int b;
if(!a1_step(r,&f,0)) goto stop;
if(!a1_enter(r,&f,4)) goto stop;
if(!a1_step(r,&f,1)) goto stop;
b=a1_select(r,&f,4); if(b<0) goto stop;
if(b==0) {
if(!a1_step(r,&f,2)) goto stop;
if(!a1_release(r,&f,1,false)) return M1_INVALID;
} else if(b==1) {
if(!a1_step(r,&f,3)) goto stop;
}
if(!a1_move(r,&f,3)) goto stop;
if(!a1_release(r,&f,0,false)) return M1_INVALID;
if(!a1_project(r)) {if(r->transport_stop || r->resource) goto stop;return M1_INVALID;}
if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;
return M1_DONE;
stop: if(r->fault) return M1_INVALID;
for(size_t i=4;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID;
a1_abandon(r,&f);
if(r->transport_stop || r->resource) {if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID;return M1_INCOMPLETE;}
return a1_project(r)?M1_DONE:M1_INCOMPLETE;
}
m1_status a1_root(run *r) {A1_GUARD(stack_entry,fill();) return root(r);}
const char *a1_empty(size_t i,bool read) {return read?"empty read source cell":"empty cell";}
const char *a1_full(size_t i) {return "full destination cell";}
const char *a1_cell_name(size_t call,size_t i,bool read) {if(i==SIZE_MAX) return a1_empty(i,read);switch(call) {} return a1_empty(i,read);}
const char *a1_cell_full(size_t call,size_t i) {if(i==SIZE_MAX) return a1_full(i);switch(call) {} return a1_full(i);}
'''.replace('SUBJECT',subject).encode()
# changed string only; source digest stays bound to original valid d.r.b0.
wrong=s.replace(b'"d.r.b0"',b'"d.other.b0"')
assert s!=wrong
out=q/'reader1'
(out/'start.json').write_text(json.dumps(d,separators=(',',':')))
for label,b in [('control',s),('wrong',wrong)]:
 (out/(label+'.c')).write_bytes(b)
 for obs in ('ordinary','linked-exact'):
  yes,rec=checker.examine(b,d,obs)
  print(label,obs,'yes',yes,'sha',hashlib.sha256(rec).hexdigest())
  if yes:
   rows=[json.loads(x) for x in rec.splitlines()]
   binders=[(x['transition'],x['selection']['binding']['binder']) for x in rows if x.get('transition')=='analysis-select' and x['selection']['kind']=='branch']
   binders += [('local',x['source']['binder']) for x in rows if x.get('event')=='local' and x['occurrence']=='a']
   print('binders',binders,'projection',rows[-1]['projection'],'lines',len(rows))
  else: print(rec.decode())
