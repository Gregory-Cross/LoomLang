import copy,json,hashlib,pathlib,sys,random
p=pathlib.Path(sys.argv[1]);c=json.loads((p/'CATALOGUE-FINAL.json').read_text());good=c['good']
def wire(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def mutate(d,m):
 d=copy.deepcopy(d)
 if 'raw_hex' in m:return bytes.fromhex(m['raw_hex']),d
 if 'op' not in m:return wire(d),d
 if m['op']=='raw':
  b=wire(d);old=m['old'].encode();new=m['new'].encode();assert b.count(old)==1;return b.replace(old,new,1),d
 p=m['path'];a=d
 if not p:return wire(m['value']),d
 for k in p[:-1]:a=a[k]
 if m['op']=='delete':del a[p[-1]]
 else:a[p[-1]]=m['value']
 return wire(d),d
def mutants(g,n):
 def walk(v,p):
  if p:yield p,'delete',None
  for x in (None,0,'?',[],{}):
   if type(v)!=type(x) or v!=x:yield p,'set',x
  if isinstance(v,dict):
   yield p+['unexpected'],'set',0
   for k,x in v.items():yield from walk(x,p+[k])
  if isinstance(v,list):
   if v:yield p,'set',v+[v[-1]]
   for i,x in enumerate(v):yield from walk(x,p+[i])
 for i,(p,op,v) in enumerate(walk(g,[])):yield dict(id=f'MUT-{n}-{i:04d}',base=n,path=p,op=op,value=v)
def key(d):
 try:
  k=d.get('fixture_key') or d['batch']+'/'+d['start']
  if type(k)!=str or '\0'in k:return 'CAT/case'
  r=d.get('reading')
  return k+('/'+r if type(r)==str else '')
 except (TypeError,KeyError,AttributeError):return 'CAT/case'
seen=set()
def emit(m,raw,d,panel):
 h=hashlib.sha256(raw).hexdigest();seen.add(h)
 print(json.dumps(dict(id=m['id'],panel=panel,base=m.get('base'),sha256=h,raw_hex=raw.hex(),key=m.get('key') or key(d),length=m.get('length'),path=m.get('path'),op=m.get('op')),ensure_ascii=False,separators=(',',':')))
old=[dict(id='GOOD-'+k,base=k) for k in good]+c['cases']+c['supplement']+[x for k in c['mutation_bases'] for x in mutants(good[k],k)]
for m in old:
 raw,d=mutate(good.get(m.get('base'),{}),m);emit(m,raw,d,'old')
rng=random.Random(422);new=0
def fresh(d,base,kind,paths):
 global new
 raw=wire(d);h=hashlib.sha256(raw).hexdigest()
 if h in seen:return
 new+=1;emit(dict(id=f'NEW-{new:04d}',base=base,path=paths,op=kind),raw,d,'new')
# 250 healthy variants (not assured admission until reference run).
for i in range(250):
 d=copy.deepcopy(good['E3' if i%2 else 'B2']);d['pool']['v']=i+3;d['grant']={'W':10+i%21,'C':i%19}
 fresh(d,'E3/B2','healthy-variant',[['pool','v'],['grant']])
# Draw along fixed places; single and paired document edits. New literal alternatives distinct from old census.
def places(x,p=()):
 if p:yield p
 if isinstance(x,dict):
  for k,v in x.items():yield from places(v,p+(k,))
 elif isinstance(x,list):
  for i,v in enumerate(x):yield from places(v,p+(i,))
keys=['E3','A3A','STRUCT','CASE','RULE','POOL','BIN','A2','A2T','B2','B3','B13','B8','SCHED','DECL','B11','GUARD']
values=[None,False,True,-1,1,2,17,'','entry','x.y','λ',[],{},[None],['bad'],{'x':None},['x',2]]
# avoid bool/negative in ordinary lexical cases? these are standard malformed JSON document forms, safe.
attempt=0
while new<5000 and attempt<100000:
 attempt+=1;k=rng.choice(keys);d=copy.deepcopy(good[k]);paths=list(places(d));chosen=rng.sample(paths,2 if attempt%3==0 else 1);kind='two' if len(chosen)==2 else 'one'
 try:
  for pa in chosen:
   parent=d
   for x in pa[:-1]:parent=parent[x]
   if rng.randrange(4)==0:
    del parent[pa[-1]]
   else:parent[pa[-1]]=copy.deepcopy(rng.choice(values))
 except (KeyError,IndexError,TypeError):continue
 fresh(d,k,kind,[list(x) for x in chosen])
assert new==5000,(new,attempt)
# Separating priority examples: two deliberately wrong places, kept as separately selected controls.
for i,(p1,p2) in enumerate([(('context','program'),('grant','W')),(('context','descriptors','profile'),('batch',)),(('program','entry'),('context','scope')),(('pool','v'),('offered',)),(('program','definitions','d','parameters'),('selection',)),(('context','descriptors','hash'),('program','entry')),(('program','definitions','d','root'),('pool',)),(('admissions',),('grant','C')),(('context','export'),('context','scope')),(('context','schedule'),('start',))]):
 d=copy.deepcopy(good['E3'])
 for pa in (p1,p2):
  par=d
  for k in pa[:-1]:par=par[k]
  par[pa[-1]]=None
 emit(dict(id=f'ORDER-{i+1:02d}',base='E3',path=[p1,p2],op='two-fixed'),wire(d),d,'order')
