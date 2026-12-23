import pathlib,sys,json,copy,subprocess,os,hashlib,base64,gzip,time,fcntl,resource,collections
q=pathlib.Path(__file__).resolve().parents[1]
def read_archive(name):
 d=q/'inputs/dot-deliveries/2026-12-23-DOT-0459-LIVING-MEMORY-IN-AN-EVALUATOR'
 m=next(x for x in json.loads((d/'LEDGER-ARCHIVES.json').read_text()) if x['path']==name)
 pieces=[]
 for x in m['parts']:
  b=(d/x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];pieces.append(b)
 z=base64.b64decode(b''.join(pieces));assert hashlib.sha256(z).hexdigest()==m['gzip_sha256']
 b=gzip.decompress(z);assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256']
 return [json.loads(x) for x in b.splitlines()]
def translate(t):
 t=copy.deepcopy(t);pool=t['pool'];pool['_empty']=['tuple',[]];pool['_none']=['case','option',0,'_empty']
 counts={'option':2,'truth':2,'order':3}
 for k,v in list(pool.items()):
  if isinstance(v,list) and v[0]=='case':pool[k]=['case',v[1],counts[v[1]],v[2],v[3]]
 # Actual E3 requires one pool reference per content.
 canon={};alias={};outpool={}
 def visit_pool(k):
  if k in alias:return alias[k]
  v=pool[k]
  if isinstance(v,int):key=('nat',v);value=v
  elif v[0]=='tuple':
   children=[visit_pool(x) for x in v[1]];key=('tuple',tuple(children));value=['tuple',children]
  else:
   child=visit_pool(v[4]);key=('case',v[1],v[2],v[3],child);value=['case',v[1],v[2],v[3],child]
  if key not in canon:canon[key]=k;outpool[k]=value
  alias[k]=canon[key];return alias[k]
 for k in ['_empty','_none',*pool]:visit_pool(k)
 pool=outpool
 defs={}
 def pattern(p,env,n,r):
  if p[0]=='var':env[p[1]]=f'{n}.r{r}.{p[1]}';return p
  assert p[0]=='case'
  return ['con',p[1],p[2],[] if p[3] is None else [pattern(p[3],env,n,r)]]
 for n,d in t['defs'].items():
  sites={}; pp={x:f'{n}.{x}' for x in d['params']};nd={'parameters':d['params'],'sites':sites};defs[n]=nd
  def walk(k,env):
   a=d['sites'][k];op=a[0]
   if op=='local':out=['local',env[a[1]]]
   elif op=='literal':out=['literal',alias[a[1]]]
   elif op=='let':
    walk(a[2],env);walk(a[3],dict(env,**{a[1]:f'{n}.{k}'}));out=['let',a[2],a[3]]
   elif op=='analysis':
    walk(a[1],env);arms=[]
    for i,(choice,key,b) in enumerate(a[3]):
     walk(b,dict(env,**{key:f'{n}.{k}.b{i}'}));arms.append([choice,b])
    if a[4] is not None:walk(a[4],env)
    out=['case_of',a[1],a[2],arms,a[4]]
   elif op in ('tuple','prim','call'):
    for child in a[-1]:walk(child,env)
    out=a
   elif op=='case':walk(a[3],env);out=a
   elif op=='length':walk(a[1],env);out=a
   elif op=='get':walk(a[1],env);walk(a[2],env);out=a
   else:raise ValueError(op)
   sites[k]=out
  if 'root'in d:walk(d['root'],pp);nd['root']=d['root']
  else:
   nd['rules']=[]
   for r,rule in enumerate(d['rules']):
    env={};ps=[pattern(p,env,n,r) for p in rule['patterns']];walk(rule['body'],env);nd['rules'].append({'body':rule['body'],'patterns':ps})
 id='Trial'+t['id'];entry=t['entry'];return {'admissions':{'h0':alias[t['arg']]},'batch':'E3','builtin_pool':['_empty','_none'], 'declarations':[], 'grant':{'W':t['W'],'C':t['C']},'offered':['h0'],'pool':pool,'selection':[entry,'entry',1],'start':id,'context':{'admission':'A0','admission_map':'M'+id,'build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P'+id,'schedule':'no-external-interruption','scope':'serial-root'},'program':{'entry':entry,'definitions':defs}}
def cap():
 limit=128*1024**2 if os.getenv("LOOM_LIGHT_CHECKS")=="yes" else 4*1024**3
 resource.setrlimit(resource.RLIMIT_AS,(limit,limit))
def run(doc,active,limit=None,obs='ordinary',exe=None):
 b=json.dumps(doc,separators=(',',':')).encode(); env=os.environ.copy()
 env.pop('LOOM_LIVE_PROFILE',None);env.pop('LOOM_LIVE_LIMIT',None)
 if active:
  env['LOOM_LIVE_PROFILE']='live-room-trial'
  if limit is not None:env['LOOM_LIVE_LIMIT']=str(limit)
 st=time.monotonic()
 with (q.parent/'loom-workshop-r5/build.lock').open('a') as lock:
  if os.getenv("LOOM_LIGHT_CHECKS")!="yes":fcntl.flock(lock,fcntl.LOCK_EX)
  st=time.monotonic()
  try:r=subprocess.run([str(exe or q/'build/evaluator'),doc['batch']+'/'+doc['start'],obs,'program-stdin',str(len(b))],input=b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=.5 if os.getenv("LOOM_LIGHT_CHECKS")=="yes" else 5,env=env,preexec_fn=cap)
  except subprocess.TimeoutExpired:return {'timeout':True}
 finallydummy=0
 sec=time.monotonic()-st
 out=r.stdout;err=r.stderr.decode(errors='replace').splitlines();lines=[];peak=None
 for x in err:
  if x.startswith('LIVE '):
   _,d,o,v,f,g,n,k=x.split();lines.append([d,o,int(v),int(f),int(g),int(n),k])
  elif x.startswith('PEAK '):peak=int(x.split()[1])
 eventstop=None;projection=None;paid=0
 try:
  for line in out.splitlines():
   x=json.loads(line)
   if x.get('kind')=='private-event':
    if x.get('phase')=='Commit':paid+=1
    elif x.get('terminal',{}).get('stop'):eventstop=[x.get('definition'),x.get('occurrence'),x['terminal']['stop'].get('axis')]
   if x.get('kind')=='public-projection':projection=x.get('projection')
 except (ValueError,TypeError): pass
 return {'rc':r.returncode,'sha':hashlib.sha256(out).hexdigest(),'bytes':len(out),'seconds':round(sec,6),'peak':peak,'live':lines,'stop':eventstop,'projection':projection,'paid':paid,'stderr_other':[x for x in err if not x.startswith(('LIVE ','PEAK '))][:3]}
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='hand':
  for t in json.loads((q/'delivery/HAND-CASES.json').read_text()):
   doc=translate(t);a=run(doc,True);print(json.dumps({'start':doc,'count':a,'refusal':run(doc,True,a['peak']-1) if a.get('peak') else None}),flush=True)
 elif mode=='panel':
  draws=read_archive('draws.jsonl');first=read_archive('first.jsonl');second=read_archive('second.jsonl')
  assert len(draws)==len(first)==len(second)==2000
  for t,a,b in zip(draws,first,second):
   r=run(translate(t),True,t['L'])
   # Preserve counts, exact classification, event demand and model peak only; no giant streams.
   oe=a['events'][-1] if a['events'] else {}
   ls=next((z for z in r.get('live',[]) if z[-1]=='refused'),None)
   outcome=(r.get('projection') or {}).get('stop',{}).get('axis') or ('return' if 'result' in (r.get('projection') or {}) else ('no-rule' if 'failure' in (r.get('projection')or{}) else 'other'))
   print(json.dumps({'id':t['id'],'model_peak':a['peak'],'model_outcome':a['outcome'],'second_peak':b['peak'],'second_outcome':b['outcome'],'model_last':oe.get('site'),'actual_peak':r.get('peak'),'actual_outcome':outcome,'actual_stop':r.get('stop'),'live_refusal':ls,'rc':r.get('rc'),'digest':r.get('sha'),'paid':r.get('paid'),'err':r.get('stderr_other')}),flush=True)
