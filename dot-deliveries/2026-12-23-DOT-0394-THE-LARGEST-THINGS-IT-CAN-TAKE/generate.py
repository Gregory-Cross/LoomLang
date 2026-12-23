import json
def bits(x):return max(1,x.bit_length())
def doc(f,n):
 p={'one':1,'zero':0,'empty':['tuple',[]]};ds={};s={};decl=[];x='one';W=2;C=0;expected=1
 def put(k,a):s[k]=a;return k
 def read(k,b='main.x'):return put(k,['local',b])
 def lit(k,v):return put(k,['literal',v])
 def fn(name,ps,r=None,rules=None):
  nonlocal s
  ds[name]={'parameters':ps,'sites':s}
  if r is not None:ds[name]['root']=r
  else:ds[name]['rules']=rules
  s={}
 if f=='definitions':
  fn('main',['x'],read('r'))
  for i in range(n):name='d'+str(i);fn(name,['x'],read('r',name+'.x'))
 elif f in ('places','tuple'):
  fn('main',['x'],put('r',['tuple',[read('v'+str(i)) for i in range(n)]]));W=3*n+2;C=n+1
  expected='⟨'+','.join(['1']*n)+'⟩'
  if f=='places':W=0;C=0;expected='work-stop'
 elif f=='nesting':
  r=read('out','main.l'+str(n-1))
  for i in range(n-1,-1,-1):r=put('l'+str(i),['let',read('v'+str(i),'main.x' if i==0 else 'main.l'+str(i-1)),r])
  fn('main',['x'],r);W=n+2
 elif f=='parameters':
  fn('main',['x'],put('r',['call','helper',[read('a'+str(i)) for i in range(n)]]));fn('helper',['p'+str(i) for i in range(n)],read('r','helper.p0'));W=n+3
 elif f in ('rules','branches'):
  decl=[['tag',n]];p['arg']=['case','tag',n,n-1,'empty'];x='arg'
  if f=='branches':fn('main',['x'],put('r',['case_of',read('sub'),'tag',[[i,lit('r'+str(i),'one')] for i in range(n)],None]));W=3
  else:
   fn('main',['x'],put('r',['call','helper',[read('arg')]]));rr=[{'patterns':[['con','tag',i,[]]],'body':lit('r'+str(i),'one')} for i in range(n)];fn('helper',['p'],rules=rr);W=4
 elif f in ('waiting','run'):
  if n in (0,1):x='one' if n else 'zero'
  else:p['arg']=n;x='arg'
  fn('main',['x'],put('r',['call','loop',[read('arg')]]))
  cmp=put('cmp',['prim','compare',[read('nr','loop.n'),lit('z','zero')]])
  step=put('step',['prim','sub',[read('ns','loop.n'),lit('o','one')]])
  call=put('callsite',['call','loop',[step]])
  if f=='waiting':call=put('keep',['let',call,read('back','loop.keep')])
  fn('loop',['n'],put('r',['case_of',cmp,'order',[[1,lit('done','zero')],[2,call]],lit('bad','zero')]));expected=0
  W=3;C=0
  for k in range(n+1):
   a=bits(k);b=1;m=a;q=bits(2*(a+b+2));W+=2+a+b+4+4*q+(2*m if a==b else 0);C+=2
   if k:W+=2+2*a+b+4*q+2*(m+1)+1+(f=='waiting');C+=bits(k-1)
   else:W+=1
 elif f=='names':
  name='d'*n;fn(name,['x'],read('r',name+'.x'))
 elif f=='pool':
  for i in range(2,n):p['p'+str(i)]=i
  fn('main',['x'],read('r'))
 elif f in ('doc-bytes','commandline'):
  fn('main',['x'],read('r'))
 elif f=='json-depth':
  # n con levels; choose final var vs empty child by requested parity.
  # builder sets actual exact depth later.
  decl=[['tag',1]];p['t0']=['case','tag',1,0,'empty']
  count=n
  for i in range(1,count+1):p['t'+str(i)]=['case','tag',1,0,'t'+str(i-1)]
  x='t'+str(count)
  fn('main',['x'],put('r',['call','helper',[read('arg')]]))
  pat=['var','v']
  for _ in range(count):pat=['con','tag',0,[pat]]
  fn('helper',['p'],rules=[{'patterns':[pat],'body':lit('r','one')}]);W=4
 elif f=='offered-walk':
  p['t']=['tuple',['one']*(n-1)];x='t';fn('main',['x'],put('r',['length',read('a')]));W=3+bits(n-1);C=bits(n-1);expected=n-1
 elif f=='reserved-fresh':
  for i in range(2,n+2):p['r'+str(i)]=i
  fn('main',['x'],read('r'))
 elif f=='reserved-grounds':
  decl=[['tag',1]];p['bad']=['case','tag',2,0,'empty'];p['t']=['tuple',['bad']*n];fn('main',['x'],read('r'))
 else:raise ValueError(f)
 entry=next(iter(ds))
 d={'batch':'DOT0394','start':f+'-'+str(n),'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','scope':'serial-root','schedule':'no-external-interruption'},'pool':p,'admissions':{'input':x},'offered':['input'],'grant':{'W':0 if f=='places' else 10000000,'C':10000000},'declarations':decl,'program':{'entry':entry,'definitions':ds},'selection':[entry,'entry',1],'builtin_pool':[]}
 if f=='reserved-fresh':d['builtin_pool']=['r'+str(i) for i in range(2,n+2)]
 if f=='reserved-grounds':d['builtin_pool']=['t'];expected='preentry-ground'
 return d,[W,C],expected
def canonical(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def depth(x):
 if isinstance(x,dict):return 1+max(map(depth,x.values()),default=0)
 if isinstance(x,list):return 1+max(map(depth,x),default=0)
 return 0
def make(f,n):
 if f=='json-depth':
  for k in range(35):
   d,w,v=doc(f,k)
   if depth(d)==n:break
   # final zero-child constructor adds one container to deepest pattern.
   rr=d['program']['definitions']['helper']['rules'][0];pat=rr['patterns'][0]
   while pat[0]=='con':prev=pat;pat=pat[3][0]
   if k:
    prev[3][0]=['con','tag',0,[]]
    if depth(d)==n:break
  else:raise ValueError(n)
  d['start']=f+'-'+str(n)
 else:d,w,v=doc(f,n)
 b=canonical(d)
 if f in ('doc-bytes','commandline'):
  assert len(b)<=n;b+=b' '*(n-len(b))
 if f=='json-depth':assert depth(d)==n
 return d,b,w,v
