"""Freeze ordinary mathematical input families and build resolved starts.
Run with staged public examples directory and fresh scratch destination.
Uses only adapter read from exact supplied examples/run.py.
"""
import sys,json,hashlib,importlib.util
from pathlib import Path
EX=Path(sys.argv[1]);DST=Path(sys.argv[2]);DST.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('bound_example_adapter',EX/'run.py');adapter=importlib.util.module_from_spec(spec);spec.loader.exec_module(adapter)
def raw(x):return json.dumps(x,separators=(',',':')).encode()
def prime(n):
 leaf={'leaf':True}
 if n==2:p=leaf
 elif n==5:p={'g':2,'factors':[{'q':2,'k':2,'t':2,'proof':leaf}]}
 else:return json.loads((EX/'08-prime-proof-tree/input-1.json').read_text())['data']
 return {'question':{'n':n,'claim':'prime'},'evidence':{'proof':p}}
def shortest(n):
 return {'question':{'n':n,'s':1,'t':n,'edges':[[i,i+1,1] for i in range(1,n)],'claim':'distance','distance':n-1},'evidence':{'S':[1]*n,'T':[1]*n,'P':list(range(n)),'path':list(range(1,n))}}
def pell(d,a0,x,y,period):return {'question':{'d':d,'claim':'plus','x':x,'y':y},'evidence':{'a0':a0,'period':period}}
def planar(n):
 edges=[[i,(i+1)%n] for i in range(n)]
 rotations=[sorted([2*i,2*((i-1)%n)+1]) for i in range(n)]
 faces=[list(range(0,2*n,2)),[1]+list(range(2*n-1,1,-2))]
 darts=[]
 for j in range(2*n):
  origin=edges[j//2][j%2];face=j%2
  darts.append([origin,rotations[origin].index(j),face,faces[face].index(j),j^1])
 return {'question':{'n':n,'edges':edges,'claim':'planar'},'evidence':{'rotations':rotations,'darts':darts,'faces':faces,'forest':[[0,0,n]]+[[0,i,i-1] for i in range(1,n)]}}
def polynomial(n):return {'question':{'coefficients':[2]+[0]*(n-1)+[1],'claim':'eisenstein'},'evidence':{'prime':2,'shift':0}}
def code(n):return {'question':{'n':n,'G':[[1]*n],'d':n,'claim':'plain'},'evidence':{'witness':[[1],[1]*n],'lower':[[0]*n,[1]*n]}}
cases=[
 [3,7,15],
 [2,9,31],
 [0,3,8],
 [[],[2,5,2],list(range(1,9))],
 [{'case':'option','number':0,'payload':[]},{'case':'option','number':1,'payload':7},{'case':'option','number':1,'payload':255}],
 [[2,1],[6,3],[18,9]],
 [[5,3],[3,5],[100,7]],
 [prime(n) for n in (2,5,7)],
 [shortest(n) for n in (2,3,5)],
 [pell(2,1,3,2,[[1,1,2]]),pell(3,1,2,1,[[1,2,1],[1,1,2]]),pell(5,2,9,4,[[2,1,4]])],
 [planar(n) for n in (3,4,5)],
 [polynomial(n) for n in (2,3,4)],
 [code(n) for n in (1,3,5)],
 [[n,[[i,i+10] for i in range(k)],list(range(k))] for n,k in ((4,2),(16,4),(64,8))]
]
catalogue=json.loads((EX/'catalogue.json').read_text());docs=[];freeze=[]
for row,inputs in zip(catalogue,cases):
 t=json.loads((EX/row['name']/'program.json').read_text())
 for ix,data in enumerate(inputs,1):
  name='shelf-'+row['name'][:2]+'-'+str(ix)
  # Healthy ordinary full funding, same uniform grant for all; no limit experiments.
  doc,_,claim=adapter.make_start(t,row['kind'],{'data':data,'grant':{'W':10_000_000,'C':10_000_000}})
  doc['context']['descriptors']['profile']='a4-pair';doc['batch']='hold665';doc['start']=name
  docs.append(doc);freeze.append({'name':name,'data':data,'claim':claim,'family':row['name'],'size_index':ix})
# Source builder for four families of small, benign computations.
def loc(n):return ('local',n)
def lit(n):return ('literal',n)
def prim(o,a,b):return ('prim',o,a,b)
def call(o,*a):return ('call',o,a)
def tup(*a):return ('tuple',a)
def let(n,a,b):return ('let',n,a,b)
def case(a,arms,els):return ('case_of',a,'order',arms,els)
def makeprog(funs,data,name):
 pool={};rev={}
 def put(v):
  if v in rev:return rev[v]
  k='p'+str(len(rev));rev[v]=k
  pool[k]=v if type(v)is int else ['tuple',[put(x) for x in v]]
  return k
 defs={}
 for d,params,body in funs:
  sites={};i=0
  def go(e,env):
   nonlocal i
   i+=1;s='s'+str(i);op=e[0];E=lambda x:go(x,env)
   if op=='local':node=[op,env[e[1]]]
   elif op=='literal':node=[op,put(e[1])]
   elif op=='prim':node=[op,e[1],[E(e[2]),E(e[3])]]
   elif op=='call':node=[op,e[1],[E(x) for x in e[2]]]
   elif op=='tuple':node=[op,[E(x) for x in e[1]]]
   elif op=='let':node=[op,E(e[2]),go(e[3],dict(env,**{e[1]:d+'.'+s}))]
   elif op=='case_of':node=[op,E(e[1]),e[2],[[k,E(a)] for k,a in e[3]],E(e[4])]
   else:raise ValueError(op)
   sites[s]=node;return s
  root=go(body,{p:d+'.'+p for p in params});defs[d]={'parameters':params,'root':root,'sites':sites}
 root=put(data);h=hashlib.sha256(raw(defs)).hexdigest()
 return {'batch':'hold665','start':name,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':h,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':10_000_000,'C':10_000_000},'declarations':[],'program':{'entry':'main','definitions':defs},'selection':['main','entry',1],'builtin_pool':[]}
x=loc('x');n=loc('n')
for k in range(1,6):
 fs=[('main',['x'],call('f0',x))]
 for j in range(k):fs.append(('f'+str(j),['x'],call('f'+str(j+1),prim('add',x,lit(1)))))
 fs.append(('f'+str(k),['x'],x))
 name='own-pipeline-'+str(k);docs.append(makeprog(fs,3,name));freeze.append({'name':name,'size':k,'family':'pipeline','expected':3+k})
 # Form a wide mathematical intermediate, inspect once, then return a tuple
 # of small independent quantities together with the order result.
 b=loc('b');a=loc('a')
 fs=[('main',['x'],let('a',prim('add',x,lit(1)),let('b',prim('compare',a,lit(0)),tup(b,*[lit(j) for j in range(k*3)]))))]
 name='own-one-read-'+str(k);docs.append(makeprog(fs,2**(4*k),name));freeze.append({'name':name,'size':k,'family':'one-read','expected':'order greater and tuple of 0..'+str(3*k-1)})
 t=loc('t');fs=[('main',['x'],let('t',tup(*[x for _ in range(k)]),tup(*[t for _ in range(k)])))]
 name='own-shared-'+str(k);docs.append(makeprog(fs,5,name));freeze.append({'name':name,'size':k,'family':'shared','expected':'k pairs of shared k-field tuple of 5'})
 fs=[('main',['x'],call('walk',x)),('walk',['n'],case(prim('compare',n,lit(0)),[(1,lit(0))],prim('add',n,call('walk',prim('sub',n,lit(1))))))]
 name='own-walk-'+str(k);docs.append(makeprog(fs,k,name));freeze.append({'name':name,'size':k,'family':'walk','expected':k*(k+1)//2})
for doc,meta in zip(docs,freeze):
 blob=raw(doc);meta['start_sha256']=hashlib.sha256(blob).hexdigest()
 (DST/(meta['name']+'.json')).write_bytes(blob)
(DST/'PANEL.json').write_text(json.dumps(freeze,separators=(',',':'))+'\n')
print(len(docs))
