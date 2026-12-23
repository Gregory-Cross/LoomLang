"""Tiny machine DSL and direct resolved graph translation."""
import json,sys,pathlib,copy
P=lambda i:['p',i]
L=lambda n:['lit',n]
A=lambda a,b:['add',a,b]
S=lambda a,b:['sub',a,b]
def machines():
 out=[]
 for i in range(10):
  size=2+i%4; ar=[1+(i+j)%4 for j in range(size)]
  # cycle all states; distinct arity and a deterministic nontrivial payload update.
  states=[]
  for j,k in enumerate(ar):
   target=(j+1)%size
   args=[S(P(0),L(1))]+[A(P(h if h<k else 0),L(j+h+1)) for h in range(1,ar[target])]
   result=P(k-1) if k>1 else L(j)
   states.append(dict(arity=k,target=target,args=args,result=result))
  out.append(dict(id=f'M{i:02}',n=3+i,states=states,initial=[i+h+1 for h in range(ar[0]-1)]))
 return out
def evalexpr(e,ps):
 if e[0]=='p':return ps[e[1]]
 if e[0]=='lit':return e[1]
 a,b=map(lambda x:evalexpr(x,ps),e[1:])
 return a+b if e[0]=='add' else max(0,a-b)
def path(machine):
 ps=[machine['n']]+machine['initial']; j=0; seen=[]
 while True:
  st=machine['states'][j];seen.append(j)
  if ps[0]==0:return seen,evalexpr(st['result'],ps)
  ps=[evalexpr(e,ps) for e in st['args']];j=st['target']
def validate(machine):
 def need(b,msg):
  if not b:raise ValueError(msg)
 def nat(x):return type(x)==int and x>=0
 need(type(machine)==dict and set(machine)=={'id','n','states','initial'},'machine fields')
 need(type(machine['id'])==str and machine['id'] and nat(machine['n']),'id/countdown')
 states=machine['states'];need(type(states)==list and len(states)>0,'nonempty states')
 for st in states:
  need(type(st)==dict and set(st)=={'arity','target','args','result'},'state fields')
  need(nat(st['arity']) and st['arity']>0,'positive state arity')
 def exp(e,k):
  need(type(e)==list and len(e)>0,'expression')
  op=e[0]
  if op=='p':need(len(e)==2 and nat(e[1]) and e[1]<k,'parameter outside vector')
  elif op=='lit':need(len(e)==2 and nat(e[1]),'natural literal')
  elif op in ('add','sub'):
   need(len(e)==3,'binary expression')
   exp(e[1],k);exp(e[2],k)
  else:raise ValueError('unsupported expression')
 for st in states:
  j=st['target'];need(nat(j) and j<len(states),'unknown target')
  args=st['args'];need(type(args)==list and len(args)==states[j]['arity'],'target argument count')
  need(args and args[0]==S(P(0),L(1)),'first argument must decrease countdown')
  for e in args:exp(e,st['arity'])
  exp(st['result'],st['arity'])
 need(type(machine['initial'])==list and len(machine['initial'])==states[0]['arity']-1 and all(map(nat,machine['initial'])),'initial arity/naturals')
def compile(machine,mode):
 validate(machine)
 if mode not in ('mutual','dispatch'):raise ValueError('mode')
 states=machine['states'];K=max(s['arity'] for s in states);pool={'empty':['tuple',[]]};defs={}
 def lab(n):
  key=f'n{n}';pool[key]=n;return key
 # Distinct zero and built-in empty/none roots
 lab(0);pool['none']=['case','option',2,0,'empty']
 def definition(name,params,expr):
  sites={}
  def emit(e):
   sid=f's{len(sites)}';sites[sid]=None;op=e[0]
   if op=='local':node=['local',name+'.'+e[1]]
   elif op=='lit':node=['literal',lab(e[1])]
   elif op in ('add','sub','compare'):node=['prim',op,[emit(x) for x in e[1:]]]
   elif op=='call':node=['call',e[1],[emit(x) for x in e[2]]]
   elif op=='caseof':
    node=['case_of',emit(e[1]),'order',[[j,emit(v)]for j,v in e[2]],None]
   else:raise ValueError(e)
   sites[sid]=node;return sid
  root=emit(expr);defs[name]={'parameters':params,'root':root,'sites':sites}
 def xlate(e):
  if e[0]=='p':return ['local',f'p{e[1]}']
  if e[0]=='lit':return e
  return [e[0],xlate(e[1]),xlate(e[2])]
 def call(target,args):
  if mode=='mutual':return ['call',f'f{target}',args]
  return ['call','dispatch',[L(target)]+args+[L(0)]*(K-len(args))]
 def body(j):
  s=states[j]
  # less is impossible for natural n; explicit branch for total syntax
  return ['caseof',['compare',['local','p0'],L(0)],[(0,xlate(s['result'])),(1,xlate(s['result'])),(2,call(s['target'],[xlate(e) for e in s['args']]))]]
 if mode=='mutual':
  for j,s in enumerate(states):definition(f'f{j}',[f'p{k}' for k in range(s['arity'])],body(j))
 else:
  expr=body(len(states)-1)
  for j in reversed(range(len(states)-1)):
   expr=['caseof',['compare',['local','state'],L(j)],[(0,L(0)),(1,body(j)),(2,expr)]]
  definition('dispatch',['state']+[f'p{k}' for k in range(K)],expr)
 definition('main',['n'],call(0,[['local','n']]+[L(x) for x in machine['initial']]))
 inputref=lab(machine['n'])
 return dict(batch='DOT0357',start=machine['id']+'-'+mode,context={'admission':'demo','admission_map':'map','build':'dot-linux-reference','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'machine-'+mode,'scope':'serial-root','schedule':'no-external-interruption'},pool=pool,admissions={'input':inputref},offered=['input'],grant={'W':10_000_000,'C':10_000_000},declarations=[],program={'entry':'main','definitions':defs},selection=['main','entry',1],builtin_pool=['empty','none'])
def bits(n):return max(1,n.bit_length())
def cmpprice(a,b):
 w,z=bits(a),bits(b);p=bits(2*(w+z+2))
 return w+z+4+4*p+(2*max(w,z) if w==z else 0)
def delta(machine,visits):
 K=max(s['arity'] for s in machine['states']);W=C=0
 for j in visits:
  W+=1+K-machine['states'][j]['arity']
  for i in range(min(j+1,len(machine['states'])-1)):
   W+=2+cmpprice(j,i);C+=2
 return W,C
if __name__=='__main__':
 q=pathlib.Path(sys.argv[1]);d=q/'delivery'
 (d/'MACHINES.json').write_text(json.dumps(machines(),indent=2)+'\n')
