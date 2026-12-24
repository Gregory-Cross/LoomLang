import argparse, collections, copy, hashlib, json, lzma, pathlib, random, sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
TEST=ROOT/'work/compiler/m2/editions/E4/tests'
PLAN=ROOT/'blind/PLAN.jsonl'
def sha(x):return hashlib.sha256(x).hexdigest()
def wire(x):
 return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def rows(x,path=()):
 if isinstance(x,dict):
  yield path,x
  for k,v in x.items():yield from rows(v,path+(k,))
 elif isinstance(x,list):
  for i,v in enumerate(x):yield from rows(v,path+(i,))
def get(o,p):
 for x in p:o=o[x]
 return o
def replace(o,p,v):
 t=get(o,p[:-1]);t[p[-1]]=v
def trans(o,fn):
 return fn(o) if not isinstance(o,(dict,list)) else fn({k:trans(v,fn) for k,v in o.items()} if isinstance(o,dict) else [trans(v,fn) for v in o])
def dump(lines):return b''.join(wire(x)+b'\n' for x in lines)
def records():
 with lzma.open(TEST/'records.jsonl.xz','rt',encoding='utf8') as f:
  for l in f:
   n,ob,r=json.loads(l)
   if r:yield n,ob,r.encode()
def collect(r):
 lines=[json.loads(l) for l in r.split(b'\n') if l]
 cats=collections.defaultdict(list)
 for i,x in enumerate(lines):
  for p,d in rows(x):
   if d:
    # nested duplicates, even identical values violate exact members.
    k=sorted(d)[0];cats['duplicate'].append((i,p,k,'same'))
    k=sorted(d)[-1];cats['duplicate'].append((i,p,k,'contradict'))
   if 'reference' in d and isinstance(d['reference'], list) and len(d['reference'])==2 and d['reference'][0]=='formed':
    cats['names'].append((i,p,'formed','global-offset'))
   if 'activation' in d and type(d['activation']) is int and 'commit_ordinal' in d:
    cats['names'].append((i,p,'activation','global-paid-identity'))
   # exact range endpoints, shift all repeated identical ranges to preserve Stage/pub.
   if 'first' in d and 'last' in d and type(d['first']) is int and type(d['last']) is int:
    cats['ranges'].append((i,p,'first','offset-range'))
    cats['ranges'].append((i,p,'last','wrong-type'))
   if 'position' in d and type(d['position']) is int and ('reference' in d or 'access' in d):
    cats['ranges'].append((i,p,'position','offset-position'))
   if 'pending_arguments' in d and isinstance(d['pending_arguments'],list) and d['pending_arguments']:
    cats['waiting'].append((i,p,'pending_arguments','offset-position'))
    cats['waiting'].append((i,p,'pending_arguments','drop-frame'))
    cats['waiting'].append((i,p,'pending_arguments','wrong-child'))
   if 'stop' in d and isinstance(d['stop'],dict) and 'cause' in d['stop']:
    cats['cuts'].append((i,p,'stop','global-cause'))
    cats['cuts'].append((i,p,'stop','wrong-stop-counter'))
   if d.get('transition')=='analysis-subject-cut':
    cats['cuts'].append((i,p,'cut','drop-line'))
   if 'terminal' in d and isinstance(d['terminal'],dict) and ('refused' in d['terminal'] or 'refusal' in d['terminal']):
    cats['cuts'].append((i,p,'terminal','bad-deficit'))
   if d.get('phase') in ('WorkCheck','PairCheck','ConstructionCheck') and 'terminal' in d and 'deficits' in d:
    cats['cuts'].append((i,p,'terminal','bad-deficit'))
 return lines,cats
def wrong(v):
 if type(v) is bool:return int(v)
 if type(v) is int:return v+1
 if type(v) is str:return v+'!'
 if v is None:return False
 if isinstance(v,list):return v+[None]
 if isinstance(v,dict):return dict(v,extra=None)
 return None
def mutate(r,rec):
 lines=[json.loads(l) for l in r.split(b'\n') if l];i,p,k,op=rec
 d=get(lines[i],p)
 if op in ('same','contradict'):
  # Inject one duplicate at exact object; reconstruct via unique placeholder marker.
  old=wire(d);v=d[k] if op=='same' else wrong(d[k]);fragment=old[:-1]+b','+wire(k)+b':'+wire(v)+b'}'
  marker='__BLIND_DUPLICATE_MARKER__'
  if p:replace(lines[i],p,marker)
  else:lines[i]=marker
  blob=dump(lines);return blob.replace(wire(marker),fragment,1)
 if op=='global-offset':
  return dump([trans(x,lambda t:['formed',t[1]+1000] if isinstance(t,list) and len(t)==2 and t[0]=='formed' and type(t[1]) is int else t) for x in lines])
 if op=='global-paid-identity':
  old=copy.deepcopy(d)
  # only dictionaries equal to selected paid identity, preserving repeated claims
  return dump([trans(x,lambda t:dict(t,activation=t['activation']+100) if isinstance(t,dict) and t==old else t) for x in lines])
 if op=='offset-range':
  old=copy.deepcopy(d)
  return dump([trans(x,lambda t:dict(t,first=t['first']+1,last=t['last']+1) if isinstance(t,dict) and t==old else t) for x in lines])
 if op=='wrong-type':
  old=copy.deepcopy(d)
  return dump([trans(x,lambda t:dict(t,last=True) if isinstance(t,dict) and t==old else t) for x in lines])
 if k=='position':
  old=copy.deepcopy(d)
  return dump([trans(x,lambda t:dict(t,position=t['position']+1) if isinstance(t,dict) and t==old else t) for x in lines])
 if k=='pending_arguments':
  frame=copy.deepcopy(d[k][0])
  if op=='drop-frame':d[k].pop(0)
  elif op=='offset-position':
   # translate all appearances of exactly this pending frame.
   return dump([trans(x,lambda t:dict(t,position=t.get('position',0)+1) if isinstance(t,dict) and t==frame else t) for x in lines])
  else:
   return dump([trans(x,lambda t:dict(t,child=str(t.get('child',''))+'!') if isinstance(t,dict) and t==frame else t) for x in lines])
 elif op=='global-cause':
  old=d[k]['cause']
  # preserve agreement across immediate stop/cut/projection, but not independent start context.
  def change(t):
   if isinstance(t,dict) and t.get('cause')==old and ('after' in t or 'committed_prefix' in t or len(t)==1):
    return dict(t,cause=old+'!')
   return t
  # trans() would change start_context schedule too; still wrong fixed start, coherent within record.
  return dump([trans(x,change) for x in lines])
 elif op=='wrong-stop-counter':
  d[k]['committed_prefix']=d[k].get('committed_prefix',0)+1
 elif op=='drop-line':lines.pop(i)
 elif op=='bad-deficit':
  d['deficits']=[1,1] if d.get('deficits')!=[1,1] else [2,2]
 return dump(lines)
def plan():
 candidates=collections.defaultdict(list)
 # sample deterministic 500 unique changed records; use smaller source records preferentially.
 for n,ob,r in records():
  if len(r)>500000:continue
  lines,cats=collect(r)
  for cat,v in cats.items():
   # deterministic per-record bounded sample, no checker feedback
   vs=sorted(v,key=lambda x:sha(wire([n,ob,x,'0533-blind-v1'])))[:15]
   for rec in vs:
    b=mutate(r,rec)
    if b==r:continue
    h=sha(b)
    candidates[cat].append((sha(wire([n,ob,rec,'0533-blind-v1'])),dict(category=cat,name=n,observer=ob,recipe=rec,original_sha256=sha(r),mutated_sha256=h,bytes=len(b))))
 out=[]
 for cat in ('duplicate','names','ranges','waiting','cuts'):
  seen=set();count=0
  for _,item in sorted(candidates[cat],key=lambda z:z[0]):
   if item['mutated_sha256'] in seen:continue
   seen.add(item['mutated_sha256']);out.append(item);count+=1
   if count==100:break
  assert count==100,(cat,count)
 PLAN.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in out))
 print('frozen',len(out),sha(PLAN.read_bytes()),'categories',dict(collections.Counter(x['category'] for x in out)))
if __name__=='__main__':
 if sys.argv[1]=='plan':plan()
