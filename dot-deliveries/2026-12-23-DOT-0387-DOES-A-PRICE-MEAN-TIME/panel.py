import json,hashlib
def bits(x):return max(1,x.bit_length())
def make(f,n):
 ds={};pool={'zero':0,'one':1,'empty':['tuple',[]]}
 decl=[];s={}
 def put(k,a):s[k]=a;return k
 def read(k,b='main.x'):return put(k,['local',b])
 def lit(k,l):return put(k,['literal',l])
 def defn(name,ps,root=None,rules=None):
  nonlocal s
  ds[name]={'parameters':ps,'sites':s}
  if root is not None:ds[name]['root']=root
  else:ds[name]['rules']=rules
  s={}
 x=0;W=C=0
 if f in ('add','sub','compare','wrong-kind'):
  a=(1<<n)-1;b=(1<<(n-1))+1;pool['a']=a;pool['b']=b;x='a';op=f if f!='wrong-kind' else 'add'
  root=put('r',['prim',op,[read('l'),lit('q','empty' if f=='wrong-kind' else 'b')]])
  defn('main',['x'],root);p=bits(2*(2*n+2))
  if f=='add':W=3+2*n+3*(n+1)+4*p;C=bits(a+b)
  elif f=='sub':W=3+3*n+2*(n+1)+4*p;C=bits(max(0,a-b))
  elif f=='compare':W=3+2*n+4+4*p+2*n;C=2
  else:W=3+n+2;C=0
 elif f=='wide-tuple':
  root=put('r',['tuple',[read('v'+str(i)) for i in range(n)]]);defn('main',['x'],root);x='one';W=1+n+(2*n+1);C=n+1
 elif f in ('length','get-inside','get-outside'):
  pool['t']=['tuple',['one']*n];x='t'
  if f=='length':root=put('r',['length',read('a')]);W=2+1+bits(n);C=bits(n)
  else:
   i=n-1 if f=='get-inside' else (1<<n)-1;pool['idx']=i
   # avoid duplicate pool value n=1 (panel n>=8)
   root=put('r',['get',read('a'),lit('i','idx')]);W=3+2+bits(i);C=0
  defn('main',['x'],root)
 elif f=='case':
  pool['a']=(1<<n)-1;x='a';decl=[['tag',1]];defn('main',['x'],put('r',['case','tag',0,read('a')]));W=n+4;C=2
 elif f=='call-arity':
  root=put('r',['call','helper',[read('a'+str(i)) for i in range(n)]]);defn('main',['x'],root);defn('helper',['p'+str(i) for i in range(n)],read('body','helper.p0'));x='one';W=n+3;C=0
 elif f=='branches':
  decl=[['tag',n]];pool['arg']=['case','tag',n,n-1,'empty'];x='arg'
  root=put('r',['case_of',read('subject'),'tag',[[i,lit('b'+str(i),'one')] for i in range(n)],None]);defn('main',['x'],root);W=3;C=0
 elif f=='rules':
  decl=[['tag',n]];pool['arg']=['case','tag',n,n-1,'empty'];x='arg'
  defn('main',['x'],put('r',['call','helper',[read('arg')]]))
  rr=[{'patterns':[['con','tag',i,[]]],'body':lit('b'+str(i),'one')} for i in range(n)]
  defn('helper',['p'],rules=rr);W=4;C=0
 elif f=='dead-defs':
  defn('main',['x'],read('r'));x='one';W=2;C=0
  for i in range(n):defn('d'+str(i),['p'],read('r','d'+str(i)+'.p'))
 elif f=='chain':
  x='one'
  root=read('out','main.l'+str(n-1))
  for i in range(n-1,-1,-1):
   init=read('a'+str(i),'main.x' if i==0 else 'main.l'+str(i-1));root=put('l'+str(i),['let',init,root])
  defn('main',['x'],root);W=n+2;C=0
 elif f=='dag':
  x='one';root=read('out','main.l'+str(n-1))
  for i in range(n-1,-1,-1):
   b='main.x' if i==0 else 'main.l'+str(i-1)
   init=put('t'+str(i),['tuple',[read('v'+str(i)+'a',b),read('v'+str(i)+'b',b)]])
   root=put('l'+str(i),['let',init,root])
  defn('main',['x'],root);W=7*n+2;C=3*n
 elif f=='wide-return':
  pool['a']=['natural',n,'1'*n];x='a';defn('main',['x'],read('r'));W=2;C=0
 else:raise ValueError(f)
 d={'batch':'DOT0387','start':f+'-'+str(n),'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','scope':'serial-root','schedule':'no-external-interruption'},'pool':pool,'admissions':{'input':x},'offered':['input'],'grant':{'W':10000000,'C':10000000},'declarations':decl,'program':{'entry':'main','definitions':ds},'selection':['main','entry',1],'builtin_pool':[]}
 return d,[W,C]
def panel():
 for f in ('add','sub','compare','wrong-kind','wide-tuple','length','get-inside','get-outside','case','call-arity','branches','rules','dead-defs','chain','dag','wide-return'):
  ns=[1,4,8,12] if f=='dag' else [64,256,1024,4096] if f=='wide-return' else [16,64,256,1024] if f in ('branches','rules','dead-defs','chain') else [8,32,128,512]
  for n in ns:yield f,n,*make(f,n)
def canonical(d):return (json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode()
if __name__=='__main__':
 for f,n,d,w in panel():print(json.dumps({'family':f,'n':n,'expected':w,'bytes':len(canonical(d)),'sha':hashlib.sha256(canonical(d)).hexdigest(),'document':d},separators=(',',':')))
