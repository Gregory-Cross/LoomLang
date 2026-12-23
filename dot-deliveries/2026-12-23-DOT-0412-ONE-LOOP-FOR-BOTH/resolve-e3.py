"""Resolve current E3 subset AST into exact graph starts; no new forms translated."""
import json,pathlib,hashlib
P=pathlib.Path(__file__).parent
def enc(x):return (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode()
pr={(r['task'],r['mode']):r for r in map(json.loads,(P/'PREDICTIONS.jsonl').read_text().splitlines())}
out=P/'E3-STARTS';out.mkdir()
for f in sorted((P/'programs').glob('*-E3.json')):
 d=json.loads(f.read_text());defs={};pool={};cache={}
 def mk(v):
  a=v if type(v)==int else ['tuple',[mk(x) for x in v]]
  s=enc(a)
  if s not in cache: k='v'+str(len(pool));cache[s]=k;pool[k]=a
  return cache[s]
 for name,df in d['definitions'].items():
  sites={}
  def cv(e,env):
   k=e[0];s='s'+str(len(sites));sites[s]=None
   sub=lambda a:cv(a,env)
   if k=='lit':a=['literal',mk(e[1])]
   elif k=='var':a=['local',env[e[1]]]
   elif k=='call':a=['call',e[1],[sub(x) for x in e[2:]]]
   elif k in ('add','sub','compare'):a=['prim',k,[sub(x) for x in e[1:]]]
   elif k in ('tuple',):a=['tuple',[sub(x) for x in e[1:]]]
   elif k in ('length','get'):a=[k,*[sub(x) for x in e[1:]]]
   elif k=='let':a=['let',sub(e[2]),cv(e[3],dict(env,**{e[1]:name+'.'+s}))]
   elif k=='choose':a=['case_of',sub(e[1]),e[2],[[j,sub(t)] for j,t in e[3]],sub(e[4]) if e[4] is not None else None]
   else:raise ValueError(k)
   sites[s]=a;return s
  root=cv(df['body'],{x:name+'.'+x for x in df['params']});defs[name]=dict(parameters=df['params'],root=root,sites=sites)
 r=pr[d['task'],'E3'];p=mk(d['input']);doc={'batch':'DOT0412','start':d['task'],'context':{'admission':'a','admission_map':'m','build':'historical-linux','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'loop-comparison','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':p},'offered':['input'],'grant':{'W':r['W'],'C':r['C']},'declarations':[],'program':{'entry':'main','definitions':defs},'selection':['main','entry',1],'builtin_pool':[]}
 (out/(d['task']+'.json')).write_bytes(enc(doc))
