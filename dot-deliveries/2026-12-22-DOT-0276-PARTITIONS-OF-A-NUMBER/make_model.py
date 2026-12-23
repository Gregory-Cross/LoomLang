"""Build two explicit E3 site trees, transpile into an ordinary paid-value model.
Stdlib only; no installed evaluator, repository imports, or native run.
"""
from pathlib import Path
from collections import Counter
import json, hashlib, sys, resource, platform

HERE=Path(__file__).resolve().parent
def local(name): return ('local',name)
def lit(n): return ('literal',n)
def call(f,*args): return ('call',f,args)
def let(x,a,b): return ('let',x,a,b)
def tup(*args): return ('tuple',args)
def case(name,j,p): return ('case',name,j,p)
def analysis(a,name,arms): return ('analysis',a,name,tuple(arms))
def prim(op,a,b): return ('prim',op,a,b)
def get(a,i): return ('get',a,i)
def add(a,b): return prim('add',a,b)
def sub(a,b): return prim('sub',a,b)
def comp(a,b): return prim('compare',a,b)
def nil(): return lit('nil')
def cons(a,b): return case('list',1,tup(a,b))
def h(x): return get(x,lit(0))
def t(x): return get(x,lit(1))
def branch(a,b,less,equal,greater):
 return analysis(comp(a,b),'order',[(0,'ignored0',less),(1,'ignored1',equal),(2,'ignored2',greater)])
def eq(a,b,yes,no): return branch(a,b,no,yes,no)
# All written references are freshened on tree emission. Body occurrence shared
# as Python syntax object does not mean same written Loom occurrence.
v=local; z=lit(0); o=lit(1); leaf=nil
common={}
def define(d,n,args,body): d[n]=(args,body)
define(common,'rev',['x','r'],analysis(v('x'),'list',[(0,'none',v('r')),(1,'p',call('rev',t(v('p')),cons(h(v('p')),v('r'))))]))
define(common,'zeros',['k','r'],eq(v('k'),z,v('r'),call('zeros',sub(v('k'),o),cons(z,v('r')))))
define(common,'last',['x','r'],analysis(v('x'),'list',[(0,'none',v('r')),(1,'p',call('last',t(v('p')),h(v('p'))))]))
A=dict(common)
define(A,'main',['n'],call('outer',v('n'),o,cons(o,call('zeros',v('n'),leaf()))))
define(A,'outer',['n','k','row'],branch(v('k'),v('n'),
 call('outer',v('n'),add(v('k'),o),call('rowbuild',v('row'),call('zeros',v('k'),leaf()),leaf(),leaf())),
 call('outer',v('n'),add(v('k'),o),call('rowbuild',v('row'),call('zeros',v('k'),leaf()),leaf(),leaf())),
 call('last',v('row'),z)))
define(A,'rowbuild',['old','front','rear','out'],analysis(v('old'),'list',[
 (0,'end',call('rev',v('out'),leaf())),
 (1,'p',analysis(v('front'),'list',[
  (0,'empty',call('rowbuild',v('old'),call('rev',v('rear'),leaf()),leaf(),v('out'))),
  (1,'q',let('s',add(h(v('p')),h(v('q'))),call('rowbuild',t(v('p')),t(v('q')),cons(v('s'),v('rear')),cons(v('s'),v('out')))))
 ]))
]))
B={}
define(B,'main',['n'],call('next',v('n'),o,cons(o,leaf())))
define(B,'next',['n','i','history'],branch(v('i'),v('n'),
 call('next',v('n'),add(v('i'),o),cons(call('scan',v('history'),o,o,o,z,z,z,z),v('history'))),
 call('next',v('n'),add(v('i'),o),cons(call('scan',v('history'),o,o,o,z,z,z,z),v('history'))),
 analysis(v('history'),'list',[(0,'nil',z),(1,'p',h(v('p')))])))
def hit():
 return let('pos1',eq(v('sign'),z,add(v('pos'),h(v('p'))),v('pos')),
        let('neg1',eq(v('sign'),z,v('neg'),add(v('neg'),h(v('p')))),
        eq(v('phase'),z,
          call('scan',v('tail'),v('later'),add(v('g'),v('k')),v('k'),o,v('sign'),v('pos1'),v('neg1')),
          call('scan',v('tail'),v('later'),add(v('g'),add(add(v('k'),v('k')),o)),add(v('k'),o),z,sub(o,v('sign')),v('pos1'),v('neg1')))))
define(B,'scan',['xs','offset','g','k','phase','sign','pos','neg'],analysis(v('xs'),'list',[
 (0,'empty',sub(v('pos'),v('neg'))),
 (1,'p',let('tail',t(v('p')),let('later',add(v('offset'),o),eq(v('offset'),v('g'),hit(),
    call('scan',v('tail'),v('later'),v('g'),v('k'),v('phase'),v('sign'),v('pos'),v('neg'))))))
]))
PROGRAMS={'A':A,'B':B}
def resolved(defs):
 out={}
 for d,(params,body) in defs.items():
  nodes={}
  def emit(e,env):
   site='s'+str(len(nodes)+1); nodes[site]=None
   op=e[0]
   if op=='literal':
    node=['literal','nil' if e[1]=='nil' else 'n'+str(e[1])]
   elif op=='local': node=['local',env[e[1]]]
   elif op=='let':
    i=emit(e[2],env); b=emit(e[3],{**env,e[1]:d+'.'+site});node=['let',i,b]
   elif op=='analysis':
    x=emit(e[1],env); arms=[]
    for j,(tag,binder,expr) in enumerate(e[3]):
     arms.append([tag,emit(expr,{**env,binder:d+'.'+site+'.b'+str(j)})])
    node=['case_of',x,e[2],arms,None]
   elif op=='call':node=['call',e[1],[emit(x,env) for x in e[2]]]
   elif op=='case':node=['case',e[1],e[2],emit(e[3],env)]
   elif op=='tuple':node=['tuple',[emit(x,env) for x in e[1]]]
   elif op=='prim':node=['prim',e[1],[emit(e[2],env),emit(e[3],env)]]
   elif op=='get':node=['get',emit(e[1],env),emit(e[2],env)]
   else:raise ValueError(op)
   nodes[site]=node;return site
  root=emit(body,{p:d+'.'+p for p in params})
  out[d]={'parameters':params,'sites':nodes,'root':root}
 return {'entry':'main','definitions':out}

# Values carry exact mathematical contents, independent of backing identity.
class Case:
 __slots__=('name','tag','payload')
 def __init__(self,name,tag,payload): self.name,self.tag,self.payload=name,tag,payload
NIL=Case('list',0,())
NONE=Case('option',0,())
ORDER=tuple(Case('order',i,()) for i in range(3))
class Capped(Exception): pass
CAP=25_000_000
TOTALCAP=120_000_000
TOTAL=0
class Meter:
 def __init__(self): self.w=self.c=self.events=self.lets=self.analyses=self.calls=self.tailjumps=0;self.rows=Counter();self.pairs={}
 def cash(self,row,w,c):
  global TOTAL
  if self.events>=CAP or TOTAL>=TOTALCAP: raise Capped()
  self.events+=1;TOTAL+=1;self.w+=w;self.c+=c
  self.rows[row]+=1
  p=self.pairs.get(row)
  if p is None:self.pairs[row]=[w,c]
  else:p[0]+=w;p[1]+=c
 def stat(self):
  return dict(W=self.w,C=self.c,paid=self.events,let_lines=self.lets,analysis_lines=2*self.analyses,record_lines=self.events+self.lets+2*self.analyses+1,calls=self.calls,self_tail_jumps=self.tailjumps,rows=dict(self.rows),pairs=self.pairs)
def bits(x): return max(1,x.bit_length())
def ht(x): return bits(x) if type(x) is int else 1
def paid_read(m,value,which):m.cash(which,1,0);return value
def paid_get(m,x,i):
 assert type(x) is tuple and type(i) is int and i<len(x)
 m.cash('get.inside',2+bits(i),0);return x[i]
def paid_tuple(m,x):
 m.cash('tuple.form',sum(map(ht,x))+len(x)+1,len(x)+1);return x
def paid_case(m,name,j,p):
 m.cash('case.form',ht(p)+2,2);return Case(name,j,p)
def paid_prim(m,op,x,y):
 assert type(x) is int and type(y) is int
 a,b=bits(x),bits(y);m0=max(a,b);p=bits(2*(a+b+2))
 if op=='add':
  ans=x+y;m.cash('add.natural',a+b+3*(m0+1)+4*p,bits(ans))
 elif op=='sub':
  ans=max(x-y,0);m.cash('sub.natural',a+b+a+2*(m0+1)+4*p,bits(ans))
 elif op=='compare':
  ans=ORDER[0 if x<y else 1 if x==y else 2]
  m.cash('compare.same-width' if a==b else 'compare.different-width',a+b+4+4*p+(2*m0 if a==b else 0),2)
 else:raise ValueError(op)
 return ans

# Transpile resolved JSON to Python functions with exactly ordered child visits.
# A tail call to the same definition updates all parameters together and continues.
def compiled(program):
 defs=program['definitions'];lines=[]
 for name,d in defs.items():
  args=d['parameters'];nodes=d['sites'];seq=[0]
  def fresh():
   seq[0]+=1;return 'v'+str(seq[0])
  def line(i,s):lines.append(' '*i+s)
  def emit(site,env,i,tail=False,dest=None):
   n=nodes[site];op=n[0]
   def child(s):
    var=fresh();emit(s,env,i,False,var);return var
   def finish(expression):
    line(i,('return ' if tail else dest+' = ')+expression)
   if op=='literal':finish("paid_read(m,"+('NIL' if n[1]=='nil' else n[1][1:])+",'literal.read')")
   elif op=='local':finish("paid_read(m,"+env[n[1]]+",'local.read')")
   elif op=='let':
    val=child(n[1]);line(i,'m.lets += 1')
    emit(n[2],{**env,name+'.'+site:val},i,tail,dest)
   elif op=='case_of':
    line(i,'m.analyses += 1');val=child(n[1])
    line(i,f"assert isinstance({val},Case) and {val}.name=={n[2]!r}")
    for j,(tag,body) in enumerate(n[3]):
     line(i,('if' if j==0 else 'elif')+f' {val}.tag=={tag}:')
     bind=fresh();line(i+1,bind+' = '+val+'.payload')
     emit(body,{**env,name+'.'+site+'.b'+str(j):bind},i+1,tail,dest)
    line(i,"else: raise AssertionError('uncovered choice')")
   elif op=='call':
    vals=[child(s) for s in n[2]];line(i,"m.cash('call.ordinary',1,0);m.calls += 1")
    if tail and n[1]==name:
     line(i,'m.tailjumps += 1')
     line(i,','.join('p'+str(j) for j in range(len(args)))+(' ,' if len(args)==1 else '')+' = '+','.join(vals)+(',' if len(vals)==1 else ''))
     line(i,'continue')
    else:finish('fn_'+n[1]+'(m,'+','.join(vals)+')')
   elif op=='tuple':
    vals=[child(s) for s in n[1]];finish('paid_tuple(m,('+','.join(vals)+(',' if len(vals)==1 else '')+'))')
   elif op=='case': val=child(n[3]);finish('paid_case(m,'+repr(n[1])+','+str(n[2])+','+val+')')
   elif op=='prim':
    vals=[child(s) for s in n[2]];finish('paid_prim(m,'+repr(n[1])+','+','.join(vals)+')')
   elif op=='get':
    a=child(n[1]);b=child(n[2]);finish('paid_get(m,'+a+','+b+')')
   else:raise ValueError(op)
  line(0,'def fn_'+name+'(m,'+','.join('p'+str(j) for j in range(len(args)))+'):')
  line(1,'while True:')
  emit(d['root'],{name+'.'+a:'p'+str(j) for j,a in enumerate(args)},2,True)
  lines.append('')
 source='\n'.join(lines)+'\n';env=globals().copy();exec(compile(source,'<generated-paper-model>','exec'),env)
 return env['fn_main'],source

# Independent mathematical oracle using successive polynomial product
# multiplication. It does not traverse either programme, and its coefficient
# update starts fresh for every factor.
def oracle(N):
 p=[1]+[0]*N
 for k in range(1,N+1):
  q=[0]*(N+1)
  for j,a in enumerate(p):
   if a:
    for i in range(j,N+1,k): q[i]+=a
  p=q
 return p

def audit(program):
 defs=program['definitions'];count=0;counts=Counter()
 for name,d in defs.items():
  ns=d['sites'];seen=set()
  def walk(s,scope):
   nonlocal count
   assert s not in seen and s!='entry' and s not in d['parameters'];seen.add(s);count+=1
   n=ns[s];op=n[0];counts[op]+=1
   if op=='local': assert n[1] in scope
   elif op=='literal': assert n[1] in ('nil','n0','n1')
   elif op=='let':walk(n[1],scope);walk(n[2],scope|{name+'.'+s})
   elif op=='case_of':
    walk(n[1],scope);assert {x[0] for x in n[3]}==set(range(2 if n[2]=='list' else 3));assert n[4] is None
    for j,(tag,body) in enumerate(n[3]):walk(body,scope|{name+'.'+s+'.b'+str(j)})
   elif op in ('prim','get','call','tuple','case'):
    if op=='prim':ch=n[2];assert n[1] in ('add','sub','compare')
    elif op=='get':ch=n[1:]
    elif op=='call':ch=n[2];assert n[1] in defs and len(ch)>0 and len(ch)==len(defs[n[1]]['parameters'])
    elif op=='tuple':ch=n[1]
    else:ch=[n[3]];assert n[1]=='list' and n[2]==1
    for c in ch:
     # None of call arguments has structural root; unique previously paid origin
     # is the outer constructor/read/call event of its disjoint subtree.
     if op=='call':assert ns[c][0] not in ('let','case_of')
     if op in ('prim','get'): 
      test=c
      while ns[test][0]=='let':test=ns[test][2]
      assert ns[test][0]!='case_of' # B14 limitation
     walk(c,scope)
   else:raise ValueError(op)
  walk(d['root'],{name+'.'+p for p in d['parameters']});assert seen==set(ns)
 return {'sites':count,'defs':len(defs),'written':dict(counts)}

def doc(arm,prog,n,w,c):
 return {'batch':'dot0276','start':f'{arm}-n{n}','context':{'admission':'A0','admission_map':'M0','build':'H0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P'+arm,'schedule':'no-external-interruption','scope':'serial-root'},'pool':{'n0':0,'n1':1,'input':n,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'nil':['case','list',2,0,'empty']},'admissions':{'arg':'input'},'offered':['arg'],'grant':{'W':w,'C':c},'declarations':[['list',2]],'program':prog,'selection':['main','entry',1],'builtin_pool':['empty','none']}
def dump(path,obj,pretty=False):path.write_text(json.dumps(obj,indent=2 if pretty else None,separators=None if pretty else (',',':'),ensure_ascii=False)+'\n',encoding='utf8')

def main():
 print(platform.python_version(), 'RLIMIT_AS',resource.getrlimit(resource.RLIMIT_AS),'caps',CAP,TOTALCAP,flush=True)
 values=oracle(420);print('independent p(10),p(30),p(420),width',values[10],values[30],values[420],bits(values[420]),flush=True)
 panel=list(range(61))+[100,400,420]; rows=[]
 for arm,defs in PROGRAMS.items():
  prog=resolved(defs); print('static',arm,audit(prog),flush=True)
  fun,text=compiled(prog);(HERE/('MODEL-'+arm+'.py.txt')).write_text(text)
  # Program bytes are identical at each n apart from input and grants.
  dump(HERE/('PROGRAM-'+arm+'.json'),prog,True)
  for n in panel:
   m=Meter();m.cash('top.entry',1,0)
   try:result=fun(m,n)
   except Capped:
    print('CAPPED',arm,n,m.events,TOTAL,flush=True);raise
   assert type(result) is int and result==values[n],(arm,n,result,values[n])
   s=m.stat();assert s['paid']==sum(s['rows'].values()) and [s['W'],s['C']]==[sum(v[j] for v in s['pairs'].values()) for j in (0,1)]
   row=dict(arm=arm,n=n,value=result,width=bits(result),**s);rows.append(row)
   if n==30: dump(HERE/('START-'+arm+'-30.json'),doc(arm,prog,n,s['W'],s['C']))
   if n==0 or n in (10,30,50,60,100,400,420):print('result',arm,n,result,'W C steps lines jumps',s['W'],s['C'],s['paid'],s['record_lines'],s['self_tail_jumps'],flush=True)
 dump(HERE/'RESULTS.json',rows,True)
 print('PASS',len(rows),'comparisons','total paid',TOTAL,flush=True)
if __name__=='__main__':main()
