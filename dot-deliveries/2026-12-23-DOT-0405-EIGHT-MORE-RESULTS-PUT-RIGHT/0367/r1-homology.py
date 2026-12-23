import importlib.util,sys,json,copy,hashlib,base64,collections
from pathlib import Path
P=Path(__file__).resolve().parent/'r1-runtime.py'
sp=importlib.util.spec_from_file_location('r1_runtime',P);m=importlib.util.module_from_spec(sp);sys.modules[sp.name]=m;sp.loader.exec_module(m)
D=P.parent;enc=m.enc
g=json.loads(m.raw_archive337('PROGRAM.json'));ring=json.loads(m.raw_archive337('raw/ring.start.json'))
assert ring['program']==g
# exact seed observed from original ring start; verify every recreated old start hash later.
names=['zero','one','two','three','four','five','six','empty','nat7','nat8','nat9','nat10','nat11']
assert list(ring['pool'])[:len(names)]==names
seed={k:ring['pool'][k]for k in names}
def document(x,key,grant):
 cache={i:k for i,k in zip(range(7),names[:7])};cache[()]='empty';cache.update({i:'nat'+str(i)for i in range(7,12)})
 pool=copy.deepcopy(seed)
 def put(x):
  if x in cache:return cache[x]
  if type(x)==int:r=x
  elif isinstance(x,m.Case):r=['case',x.ch,2 if x.ch=='zrow'else 1,x.j,put(x.p)]
  else:r=['tuple',[put(a)for a in x]]
  k='q'+str(len(pool));assert k not in pool;pool[k]=r;cache[x]=k;return k
 lab=put(m.unpack(x));d=copy.deepcopy(ring);d.update(start=key,pool=pool,admissions={'input':lab},grant=grant)
 # copy original context/order, overwrite only data.
 d['program']=g;return d
def plan():
 old=list(map(json.loads,m.raw_archive337('PREDICTIONS.jsonl').splitlines()));assert len(old)==250
 peer=json.load(open(D/'WRONG-INPUTS.json'));assert len(peer)==33
 plans=[];seen=[];modelout=[];mutants=[]
 for r in old:
  d=document(r['input'],r['key'],{'W':r['W'],'C':r['C']})
  raw=enc(d);assert m.sha(raw)==r['sha256']and len(raw)==r['bytes'],r['key']
  x=m.modeled(d);ok=x['status']=='RETURN'and all(x[k]==r[k]for k in ('result','W','C','E'))
  row=dict(key=r['key'],cohort='old',expected={k:r[k]for k in ('result','W','C','E')},got=x,match=ok)
  modelout.append(row);plans.append(dict(key=r['key'],cohort='old',input=r['input'],expected=row['expected'],input_sha256=m.sha(raw),input_bytes=len(raw)))
  if len(modelout)%25==0:print('model',len(modelout),ok,flush=True)
 for i,r in enumerate(peer):
  key=f'peer-{i:02}-{r["key"]}';d=document(r['input'],key,{'W':r['W'],'C':r['C']})
  want=dict(W=r['W'],C=r['C'],E=r['E'],result=int(r['native'])if r['native'].isdigit()else r['native'])
  x=m.modeled(d);ok=x['status']=='RETURN'and all(x[k]==want[k]for k in ('result','W','C','E'))
  raw=enc(d)
  modelout.append(dict(key=key,peer_key=r['key'],cohort='new',expected=want,got=x,match=ok))
  plans.append(dict(key=key,peer_key=r['key'],cohort='new',input=r['input'],expected=want,input_sha256=m.sha(raw),input_bytes=len(raw)))
  for guard in r['notices_removal_of']:
   n,s=guard.split();sites=g['definitions'][n]['sites'];q=sites[s];assert q[0]=='case_of'
   arms=[j for j,b in q[3]if sites[b]!=['literal','zero']];assert len(arms)==1,(guard,arms)
   y=m.modeled(d,(n,s,arms[0]))
   # result must be a positive homology tag; changed certificate error is not a kill.
   killed=ok and y['status']=='RETURN'and isinstance(y['result'],str)and y['result'].startswith('homology.0(')and y['changed']>0
   mutants.append(dict(key=key,guard=guard,arm=arms[0],model=y,killed=killed))
  print(key,ok,flush=True)
 (D/'R1-MODEL-REPLAY.jsonl').write_bytes(b''.join(enc(r)+b'\n'for r in modelout))
 (D/'R1-GUARDS.jsonl').write_bytes(b''.join(enc(r)+b'\n'for r in mutants))
 (D/'R1-NATIVE-PLAN.jsonl').write_bytes(b''.join(enc(r)+b'\n'for r in plans))
 print('model',len(modelout),sum(r['match']for r in modelout),'mutants',len(mutants),sum(r['killed']for r in mutants),'guards',len({r['guard']for r in mutants if r['killed']}),flush=True)
def native():
 assert m.sha((m.R/'workshop-base356/build/evaluator').read_bytes())==json.load(open(D/'R1-BINARY-BINDINGS.json'))['binary']
 rows=list(map(json.loads,(D/'R1-NATIVE-PLAN.jsonl').open()))
 rows.sort(key=lambda r:(r['cohort']!='new',r['expected']['W']))
 with (D/'R1-NATIVE-REPLAY.jsonl').open('x',buffering=1)as f:
  for r in rows:
   a=r['expected'];d=document(r['input'],r['key'],{'W':a['W'],'C':a['C']});raw=enc(d)
   assert m.sha(raw)==r['input_sha256']and len(raw)==r['input_bytes']
   x=m.native(d,raw,cap=128<<20,seconds=4.8)
   ok=x['status']=='EXIT'and x['exit']==0 and x['stderr_bytes']==0 and not x['parse_error']and x['pre']==0 and x.get('result')==a['result']and x.get('paid')==[a['W'],a['C']]and x.get('events')==a['E']
   x.update(key=r['key'],cohort=r['cohort'],match=bool(ok),expected=a)
   f.write(enc(x).decode()+'\n');print(r['key'],ok,x['fault'],flush=True)
if __name__=='__main__':plan()if sys.argv[1]=='plan'else native()
