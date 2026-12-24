"""Create four shelf templates by preserving certificate logic and replacing exact helpers."""
import pathlib,sys,json,copy
q=pathlib.Path(sys.argv[1]);out=q/'delivery/programs';out.mkdir(exist_ok=True)
def load(n):return json.loads(next((q/'tree/examples').glob(n+'*/program.json')).read_bytes())
def save(n,d):(out/(n+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
def v(n):return ('local',n)
def lit(n):return ('literal',n)
def op(o,a,b):return ('prim',o,a,b)
def call(f,*a):return ('call',f,*a)
def get(a,b):return ('get',a,b)
def let(n,a,b):return ('let',n,a,b)
def choose(a,branches):return ('case_of',a,'order',branches)
def cmp(a,b):return op('compare',a,b)
def definition(name,parameters,expr):
 sites={}
 def make(e,env):
  k='n'+str(len(sites));sites[k]=None;o=e[0]
  if o=='local':r=['local',env[e[1]]]
  elif o=='literal':r=list(e)
  elif o=='prim':r=['prim',e[1],[make(a,env) for a in e[2:]]]
  elif o=='call':r=['call',e[1],[make(a,env) for a in e[2:]]]
  elif o=='let':r=['let',make(e[2],env),make(e[3],{**env,e[1]:name+'.'+k})]
  elif o=='case_of':r=['case_of',make(e[1],env),e[2],[[i,make(a,env)] for i,a in enumerate(e[3])],None]
  else:r=[o,*[make(a,env) for a in e[1:]]]
  sites[k]=r;return k
 root=make(expr,{p:name+'.'+p for p in parameters});return dict(parameters=parameters,root=root,sites=sites)
def setdef(d,n,params,e):d['program']['definitions'][n]=definition(n,params,e)
def prune(d,genes):
 defs=d['program']['definitions'];refs={x[1] for df in defs.values() for x in df['sites'].values() if x[0]=='call'}
 for n in genes:
  if n in defs and n not in refs:del defs[n]
 # remove mutually/self-recursive helpers once no surviving outside call refers to them
 for n in genes:
  if n in defs and all(not any(x[0]=='call' and x[1]==n for x in df['sites'].values()) for k,df in defs.items() if k!=n):del defs[n]
zero,one=lit('zero'),lit('one');a,b,p,n,g,e,acc=map(v,['a','b','p','n','g','e','acc'])
d=load('08')
setdef(d,'mul',['a','b'],op('mul',a,b))
setdef(d,'mmul',['a','b','n'],get(op('divmod',op('mul',a,b),n),one))
# exponent loop over low bits; avoid a needless square at the e=1 leaf
setdef(d,'pow',['g','e','n'],call('powbin',g,e,n,one))
step=lambda z:call('powbin',call('mmul',g,g,n),v('half'),n,z)
even=step(acc);odd=step(call('mmul',acc,g,n))
loop=let('half',op('shr',e,one),choose(cmp(op('and',e,one),zero),[even,even,odd]))
setdef(d,'powbin',['g','e','n','acc'],choose(cmp(e,zero),[acc,acc,choose(cmp(e,one),[loop,call('mmul',acc,g,n),loop])]))
prune(d,['powstep','mulstep','mmstep','addmod']);save('08',d)
d=load('10');setdef(d,'mul',['a','b'],op('mul',a,b));prune(d,['ladder']);save('10',d)
d=load('09');save('09',d)
d=load('12')
setdef(d,'nmul',['a','b'],op('mul',a,b))
setdef(d,'q_rem',['n','d'],get(op('divmod',n,v('d')),one))
setdef(d,'f_mmul',['a','b','p'],get(op('divmod',op('mul',a,b),p),one))
# Bit k of attainable degrees: include/omit each listed factor once. Degree of factor length-1.
def nxt():
 return let('deg',op('sub',call('f_len',get(a,zero)),one),call('degree_bits',get(a,one),op('or',v('mask'),op('shl',v('mask'),v('deg')))))
setdef(d,'degree_bits',['a','mask'],choose(cmp(('length',a),zero),[v('mask'),v('mask'),nxt()]))
setdef(d,'f_subset',['a','k'],op('and',op('shr',call('degree_bits',a,one),v('k')),one))
prune(d,['ladder']);save('12',d)
for k in ['08','09','10','12']:
 d=json.loads((out/(k+'.json')).read_bytes());orig=load(k)
 print(k,'old',len(orig['program']['definitions']),sum(len(a['sites']) for a in orig['program']['definitions'].values()),'new',len(d['program']['definitions']),sum(len(a['sites']) for a in d['program']['definitions'].values()))
