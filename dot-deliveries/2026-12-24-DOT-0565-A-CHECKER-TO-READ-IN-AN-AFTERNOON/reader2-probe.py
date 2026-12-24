import importlib.util,hashlib,json
P='q0565/delivery/checker.py'
spec=importlib.util.spec_from_file_location('checker',P);c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
# Synthetic source; distinct arm branches share one written LET site. No claim of authoritative admission.
d=dict(program=dict(entry='main',definitions={'main':dict(parameters=['x'],root='a',sites={'sub':['literal','s'],'init':['literal','v'],'use':['local','main.l'],'l':['let','init','use'],'a':['case_of','sub','truth',[[0,'l'],[1,'l']],None]})}),declarations={},pool={'arg':9,'e':['tuple',[]],'s':['case','truth',2,0,'e'],'v':2},context=dict(program='p',descriptors={'profile':'a3a-pair'},build='b',admission='a',admission_map='m',scope='s',schedule=None),admissions={'h':'arg'},batch='b',start='s',grant={'W':1000,'C':1000},offered=['h'],selection=None,builtin_pool=['e'])
# Independently construct the digest data.
def enc(x):
 if isinstance(x,list):return b'L'+str(len(x)).encode()+b':'+b''.join(enc(y) for y in x)
 b=x if isinstance(x,bytes) else str(x).encode();return b'A'+str(len(b)).encode()+b':'+b
tree=['main',['x'],['root',4],[['sub',['literal','s']],['init',['literal','v']],['use',['local','let',3]],['l',['let',1,2]],['a',['case_of',0,'truth',[[0,3],[1,3]],[]]]]]
rec=['P2-2',enc(['p',0,[tree]]),[],[[0,0,'s'],[0,1,'v']],[['e',['tuple',[]]],['s',['case','truth',2,0,'e']],['v',['natural',2]]],'a3a-pair','b',[['profile','a3a-pair']],['a','m'],[['h','arg']]]
sha=hashlib.sha256(enc(rec)).hexdigest()
def generate(wrong):
 def q(s):return json.dumps(s)
 def row(occ,op,parent,pos,dst=0,binding=0,binder=0,children=None,choice=0,arms='NULL',lit='NULL'):
  i=len(rows); a='NULL'
  if children:
   a=f'args_{i}';tables.append(f'static const size_t {a}[]={{'+','.join(map(str,children))+'};')
  rows.append('{'+','.join(map(str,[q(occ),q('main.'+occ),lit,op,0,0,parent,pos,q('main'),'NULL',len(children or []),binding,dst,a,'NULL',binder,choice,0,arms,'NULL']))+'}')
 rows=[];tables=[]
 row('entry','ENTRY',0,0);row('sub','LITERAL',8,1,2,lit=q('s'))
 row('init','LITERAL',4,1,2,lit=q('v'));row('use','LOCAL',4,2,4,0 if wrong else 3,7 if wrong else 4);row('l','LET',8,2,4,3,children=[2,3])
 row('init','LITERAL',7,1,2,lit=q('v'));row('use','LOCAL',7,2,4,0 if wrong else 3,7);row('l','LET',8,3,4,0 if wrong else 3,children=[5,6])
 tables.append('static const arm arms_8[]={{0,1,"main.a.b0"},{1,1,"main.a.b1"}};')
 row('a','ANALYSIS',0,0,4,children=[1,4,7],choice=2,arms='arms_8')
 def steps(a,i):return f'if(!a1_{a}(r,&f,{i})) goto stop;'
 def rel(i):return f'if(!a1_release(r,&f,{i},false)) return M1_INVALID;'
 body='int b;'+steps('step',0)+steps('enter',8)+steps('step',1)+'b=a1_select(r,&f,8); if(b<0) goto stop;'
 for j,(li,lo,le,bs) in enumerate([(2,3,4,3),(5,6,7,0 if wrong else 3)]):
  body+= ('if(b==0) {' if j==0 else '} else if(b==1) {')+steps('step',li)+steps('bind',le)+steps('step',lo)+rel(bs)+rel(1)
 body+='}'+steps('move',4)+rel(0)+'if(!a1_project(r)) {if(r->transport_stop || r->resource) goto stop;return M1_INVALID;} if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;return M1_DONE;stop: if(r->fault) return M1_INVALID; for(size_t i=5;i-->0;) if(!a1_release(r,&f,i,true)) return M1_INVALID; a1_abandon(r,&f);if(r->transport_stop || r->resource) {if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID;return M1_INCOMPLETE;} return a1_project(r)?M1_DONE:M1_INCOMPLETE;}'
 text='#include "a1.h"\n'+''.join(tables)+'static const node nodes[]={'+','.join(rows)+'};'
 text+='ticket loom_a1_tickets[6]={0};uint64_t loom_a1_visits[9]={0};open_subject loom_a1_subjects[1]={0};cell loom_a1_projection={0};static const size_t written[]={1,2,0};static const size_t first[]={0,1,2,3,4,2,3,4,8};static const m1_choice declared[]={{NULL,NULL}};static const m1_choice choices[]={{"option","2"},{"order","3"},{"truth","2"},{NULL,NULL}};static const char *const spoiled[]={NULL};'
 text+='static const image program={'+','.join(map(str,[q(sha),q('a3a-pair'),q('main'),q('main.x'),'nodes',9,6,'loom_a1_tickets','loom_a1_visits','&loom_a1_projection','NULL','NULL',0,0,'written',2,0,3,'declared',0,'choices',3,'spoiled',0,'{NULL,NULL}','first','loom_a1_subjects',1,'NULL','NULL',0]))+'};'
 text+='const image *a1_image(void) {return &program;} A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5;})static __attribute__((noinline)) m1_status root(run *r){cell frame[5]={0};activation f={.cells=frame};'+body+'m1_status a1_root(run *r) {A1_GUARD(stack_entry,fill();) return root(r);}'
 for head,kind in [('const char *a1_empty(size_t i,bool read)','empty'),('const char *a1_full(size_t i)','full'),('const char *a1_cell_name(size_t call,size_t i,bool read)','empty'),('const char *a1_cell_full(size_t call,size_t i)','full')]:
  text+=head+'{'+('return read?"empty read source x":"empty x";' if kind=='empty' else 'return "full destination x";')+'}'
 return text.encode()
for w in [False,True]:
 x=generate(w);ok,r=c.examine(x,d);print(w,hashlib.sha256(x).hexdigest(),ok, json.loads(r.splitlines()[-1])['projection'] if ok else r.decode())
