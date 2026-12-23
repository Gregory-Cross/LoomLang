"""Frozen ordinary diagnostic controls and audited prior starts, no intentional host faults."""
import pathlib,json,copy,sys,hashlib,fcntl,importlib.util
from capture import capture,sha
p=pathlib.Path('q0404');a=next((p/'inputs/dot-deliveries').glob('*0394*'))
sp=importlib.util.spec_from_file_location('generator',a/'generate.py');g=importlib.util.module_from_spec(sp);sp.loader.exec_module(g)
d,b,_,_=g.make('pool',2)
cases=[]
def add(id,doc,expect='tool',key=None):
 raw=g.canonical(doc)
 cases.append((id,doc,raw,expect,key))
def edit(id,path,value,expect='tool',base=d,delete=False):
 x=copy.deepcopy(base);h=x
 for k in path[:-1]:h=h[k]
 if delete:del h[path[-1]]
 else:h[path[-1]]=value
 add(id,x,expect)
def raw(id,old,new):
 assert b.count(old)==1,(id,b.count(old))
 cases.append((id,d,b.replace(old,new,1),'tool',None))
D=['program','definitions','main'];S=D+['sites','r']
edit('shape-object',['grant'],[])
edit('shape-array',['offered'],0)
edit('shape-string',['batch'],0)
edit('shape-natural',['grant','W'],'x')
edit('required-member',['grant'],None,delete=True)
edit('unknown-member',['extra'],0)
edit('missing-form',S,[])
edit('unknown-site-form',S,['bad'])
edit('unknown-primitive',S,['prim','mult',['r','r']])
edit('unknown-pool',['pool','one'],['bad'])
edit('binary-empty',['pool','one'],['natural',1,''])
edit('binary-width',['pool','one'],['natural',2,'1'])
edit('binary-digit',['pool','one'],['natural',1,'x'])
edit('binary-highzero',['pool','one'],['natural',2,'10'])
edit('reserved-roots',['builtin_pool'],None,delete=True)
edit('wrong-mode',['admission_mode'],'program-choice-roots')
edit('no-definition',['program','definitions'],{})
edit('root-rules',D+['rules'],[])
edit('unknown-root',D+['root'],'missing')
edit('unknown-definition',['program','entry'],'missing')
edit('local-unbound',S+[(1)],'main.no')
edit('literal-missing',S,['literal','unknown'])
edit('cycle',S,['length','r'])
edit('unreachable',D+['sites','dead'],['literal','zero'])
edit('call-unknown',S,['call','missing',[]])
edit('descriptor-canonical',['context','descriptors','canonical'],'K1')
edit('descriptor-hash',['context','descriptors','hash'],'H1')
edit('shape-profile',['context','descriptors','profile'],'unknown','pre')
edit('context-scope',['context','scope'],'other')
edit('context-export',['context','export'],'other')
edit('context-schedule',['context','schedule'],'other')
edit('unknown-scheduled-site',['context','schedule'],{'selection':['main','missing',1],'after':'hold','cause':'test'})
edit('wrong-schedule-stage',['context','schedule'],{'selection':['main','entry',1],'after':'wrong','cause':'test'})
edit('schedule-visit-zero',['context','schedule'],{'selection':['main','entry',0],'after':'hold','cause':'test'})
edit('pool-cycle',['pool','one'],['tuple',['one']])
edit('pool-duplicate',['pool','one'],0)
edit('pool-dangling',['pool','one'],['tuple',['missing']])
edit('offer-dangling',['admissions','input'],'missing')
edit('offer-duplicate',['offered'],['input','input'])
edit('offer-absent',['offered'],[])
edit('grant-missing',['grant','W'],None,'pre',delete=True)
edit('selection-zero',['selection',2],0,'observer')
edit('selection-unknown',['selection',1],'missing','observer')
edit('selection-shape',['selection'],[])
edit('selection-both',['selection'],['main','missing',0],'observer')
edit('decl-forbidden',['declarations'],[['a.b',1]])
edit('decl-duplicate',['declarations'],[['a',1],['a',1]],'pre')
edit('decl-builtin',['declarations'],[['option',2]],'pre')
# pointer escaping control with special chars; source key is valid data, unknown fixed member yields escaped pointer.
edit('pointer-escape',['~/é'],0)
raw('minus-zero',b'"zero":0',b'"zero":-0')
raw('leading-zero',b'"zero":0',b'"zero":00')
raw('decimal',b'"zero":0',b'"zero":0.0')
raw('escape',b'"batch"',b'"b\\u0061tch"')
raw('duplicate-name',b'"zero":0',b'"zero":0,"zero":0')
raw('bad-utf8',b'"pool"',b'"p\xc3ool"')
raw('control-char',b'"batch"',b'"bat\tch"')
raw('no-comma',b'"one":1,"zero":0',b'"one":1 "zero":0')
raw('missing-colon',b'"one":1',b'"one" 1')
raw('unclosed',b'"one":1',b'"one":"1')
cases.append(('trailing-bytes',d,b+b'0','tool',None))
cases.append(('wrong-key',d,b,'tool','wrong/key'))
# bounded prior axes exact generator; no old failing image beyond ordinary 0394 name threshold.
for family,ns in [('names',[64,261376,262144]),('offered-walk',[100000,100001]),('reserved-fresh',[100000,100001]),('reserved-grounds',[100000,100001])]:
 for n in ns:
  dd,bb,_,_=g.make(family,n);cases.append((family+'-'+str(n),dd,bb,'boundary',None))
for f in sorted((a/'witnesses').glob('*.json')):
 bb=f.read_bytes();cases.append(('0394-'+f.stem,json.loads(bb),bb,'prior',None))
# 0388 finite ordinary ending documents (not failure-injection). Raw malformed known small case.
a2=next((p/'inputs/dot-deliveries').glob('*0388*'))
for f in sorted((a2/'starts').glob('*.json')):
 bb=f.read_bytes()
 try:dd=json.loads(bb)
 except ValueError:dd=json.loads(b)
 if not isinstance(dd,dict):continue
 cases.append(('0388-'+f.stem,dd,bb,'prior',None))
def key(doc):
 try:k=doc.get('fixture_key') or doc['batch']+'/'+doc['start']
 except (TypeError,KeyError):k='DOT0394/pool-2'
 return k+('/'+doc['reading'] if isinstance(doc.get('reading'),str)else '')
if __name__=='__main__':
 with open('loom-workshop-r5/build.lock','a') as lk:
  fcntl.flock(lk,fcntl.LOCK_EX)
  for id,doc,raw,expect,k in cases:
   for obs in ('ordinary','linked-exact'):
    exe=[('old',p/'build/evaluator'),('joined',p/'joined/build/evaluator')]
    if id.startswith('names-')or id=='pointer-escape':exe.insert(1,('path-only',p/'path-only/build/evaluator'))
    results=[]
    for label,ev in exe:
     status,x,y=capture(ev,[k or key(doc),obs,'program-stdin',str(len(raw))],raw,timeout=30 if len(raw)>100000 else 5)
     results.append(dict(arm=label,**status))
    print(json.dumps(dict(id=id,observer=obs,input_sha256=sha(raw),input_bytes=len(raw),expected=expect,results=results),ensure_ascii=False),flush=True)
