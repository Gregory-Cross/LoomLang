"""Frozen controlled E3 timing starts. Generates only local evaluator input."""
import hashlib,json,sys
from pathlib import Path
sys.set_int_max_str_digits(0)
def defn(s,root='r',p=('x',)):return {'parameters':list(p),'sites':s,'root':root}
def doc(key,pool,ref,entry,grant=(2000000,200000),defs=None):
 d={'batch':'DOT0439','start':key,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':ref},'offered':['h'],'grant':{'W':grant[0],'C':grant[1]},'declarations':[],'program':{'entry':'main','definitions':{'main':entry,**(defs or {})}},'selection':['main','entry',1],'builtin_pool':[]}
 return d
def g(d):return json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
def scalar(key,pool,ref,node,**kw):
 return doc(key,pool,ref,defn({'r':node}),**kw)
def binary(key,pool,ref,op,other,**kw):
 return doc(key,pool,ref,defn({'a':['local','main.x'],'b':['literal',other],'r':['prim',op,['a','b']]}),**kw)
def getd(key,pool,ref,other):
 return doc(key,pool,ref,defn({'a':['local','main.x'],'b':['literal',other],'r':['get','a','b']}))
def lengthd(key,pool,ref):
 return doc(key,pool,ref,defn({'a':['local','main.x'],'r':['length','a']}))
def flat_tuple(n):
 return defn({**{f'a{i}':['local','main.x'] for i in range(n)},'r':['tuple',[f'a{i}' for i in range(n)]]})
def calls(n,nested):
 defs={'id':defn({'r':['local','id.x']})}
 s={}; prev='a';s[prev]=['local','main.x']
 if nested:
  for i in range(n):
   t=f'c{i}';s[t]=['call','id',[prev]];prev=t
  return defn(s,prev),defs
 # N flat calls; each initialized by read of x, last body returns x
 s={};s['r']=['local','main.x'];prev='r'
 for i in range(n-1,-1,-1):
  a=f'a{i}';c=f'c{i}';t=f'l{i}';s[a]=['local','main.x'];s[c]=['call','id',[a]];s[t]=['let',c,prev];prev=t
 return defn(s,prev),defs
def bindings(n,old):
 s={'r':['tuple',[f'a{i}' for i in range(n)]]}
 for i in range(n):s[f'a{i}']=['local','main.x' if old else f'main.l{n-1}']
 prev='r'
 for i in range(n-1,-1,-1):
  a=f'b{i}';t=f'l{i}';s[a]=['local','main.x'];s[t]=['let',a,prev];prev=t
 return defn(s,prev)
def doubled(k,expand):
 s={'r':['local',f'main.l{k-1}' if expand else 'main.x']};prev='r'
 for i in range(k-1,-1,-1):
  a=f'a{i}';b=f'b{i}';c=f't{i}';t=f'l{i}';binder='main.x' if i==0 else f'main.l{i-1}'
  s[a]=s[b]=['local',binder]  # same JSON contents, distinct site names
  s[c]=['tuple',[a,b]];s[t]=['let',c,prev];prev=t
 return defn(s,prev)
def rule(n,match):
 # distinct valid branch constructor alternatives; no all-variable until final if requested
 rules=[];s={}
 for i in range(n):
  t=f'v{i}';rules.append({'patterns':[['con','z',i,[]]],'body':t});s[t]=['literal','one']
 if match:
  rules.append({'patterns':[['var','y']],'body':'r'});s['r']=['literal','one']
 d=doc(f'heads-{int(match)}-{n}',{'one':1,'e':['tuple',[]],'c':['case','z',n+1,n,'e']},'c',defn({'a':['local','main.x'],'r':['call','rule',['a']]}),defs={'rule':{'parameters':['p'],'sites':s,'rules':rules}})
 d['declarations']=[['z',n+1]]
 return d
def withpad(d,n):
 raw=g(d);assert len(raw)<=n,(len(raw),n)
 return raw+b' '*(n-len(raw))
def all_cases():
 for n in (128,256,512,1024):
  v=(1<<(n-1))+3;w=v+2;b=1<<(n//2-1)
  p={'x':v,'y':w,'b':b,'e':['tuple',[]]}
  for op in ('add','sub','compare'):
   yield f'{op}-same',n,binary(f'{op}-same-{n}',p,'x',op,'y')
   if op=='compare':yield 'compare-different',n,binary(f'compare-different-{n}',p,'x',op,'b')
   yield f'{op}-wrong',n,binary(f'{op}-wrong-{n}',p,'x',op,'e')
  yield 'literal',n,scalar(f'literal-{n}',p,'x',['literal','x'])
  yield 'local',n,scalar(f'local-{n}',p,'x',['local','main.x'])
  yield 'case-form',n,doc(f'case-form-{n}',p,'x',defn({'a':['local','main.x'],'r':['case','option',1,'a']}))
 for n in (32,64,128,256):
  p={'one':1,'zero':0,'last':n-1,'out':n,'t':['tuple',['one']*n]}
  yield 'get-first',n,getd(f'get-first-{n}',p,'t','zero')
  yield 'get-last',n,getd(f'get-last-{n}',p,'t','last')
  yield 'get-out',n,getd(f'get-out-{n}',p,'t','out')
  yield 'get-wrong',n,getd(f'get-wrong-{n}',p,'t','t')
  yield 'length',n,lengthd(f'length-{n}',p,'t')
  yield 'length-wrong',n,lengthd(f'length-wrong-{n}',p,'out')
  yield 'tuple-flat',n,doc(f'tuple-flat-{n}',{'one':1},'one',flat_tuple(n))
  for nested in (False,True):
   e,defs=calls(n,nested);yield f'calls-{int(nested)}',n,doc(f'calls-{int(nested)}-{n}',{'one':1},'one',e,defs=defs)
  for old in (False,True):
   yield f'binding-{int(old)}',n,doc(f'binding-{int(old)}-{n}',{'one':1},'one',bindings(n,old))
  p2={'one':1,'e':['tuple',[]],'t':['tuple',['one']*n],'c':['case','option',1,'t']}
  yield 'analysis',n,doc(f'analysis-{n}',p2,'c',defn({'a':['local','main.x'],'r':['case_of','a','option',[[0,'none'],[1,'yes']],None],'none':['literal','e'],'yes':['literal','one']}))
 for n in (8,16,32,64):
  for m in (False,True):yield f'heads-{int(m)}',n,rule(n,m)
 for k in (4,5,6,7):
  for expand in (False,True):yield f'doubled-{int(expand)}',2**k,doc(f'doubled-{int(expand)}-{k}',{'one':1},'one',doubled(k,expand))
 for n in (128,256,512,1024):
  d=scalar(f'context-{n}',{'one':1},'one',['local','main.x']);d['context']['program']='p'*n;yield 'context',n,d
  d=scalar(f'pool-{n}',{f'p{i}':i for i in range(1,n+1)},'p1',['local','main.x']);yield 'pool',n,d
  d=scalar(f'grant-{n}',{'one':1},'one',['local','main.x'],grant=(10**(n-1),0));yield 'grant',n,d
 for n in (12500,25000,50000,100000):
  for f in ('pad','decimal','many-pool','dead-defs'):
   d=scalar(f'pre-{f}-{n}',{'one':1},'one',['local','main.x'],grant=(0,0))
   if f=='decimal':d['pool']['huge']=10**(n-len(g(d))-20)
   if f=='many-pool':
    d['pool']={f'p{i}':i for i in range(1,n//34+1)};d['admissions']['h']='p1'
   if f=='dead-defs':
    d['program']['definitions'].update({f'd{i}':defn({'r':['literal','one']}) for i in range(n//100)})
   yield f'pre-{f}',n,withpad(d,n)
if __name__=='__main__':
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
 rows=[]
 for f,n,d in all_cases():
  raw=d if isinstance(d,bytes) else g(d);name=json.loads(raw)['start'];(out/(name+'.json')).write_bytes(raw);rows.append({'family':f,'n':n,'name':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
 (out/'index.json').write_text(json.dumps(rows,indent=2)+'\n')
 print(len(rows))
