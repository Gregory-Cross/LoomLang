import json,copy,pathlib,hashlib,sys,collections,random
q=pathlib.Path(__file__).resolve().parents[1]
def docs(ed):
 p=q/ed/'compiler/m2/editions'/ed.upper()/'tests'
 if ed=='e3': return [(f.stem,f.read_bytes()) for f in sorted((p/'documents').glob('*.json'))]
 return [(f'line-{i+1}',r+b'\n') for i,r in enumerate((p/'starts.jsonl').read_bytes().splitlines())]
def basic(ed):
 # finite small well-shaped templates, selected without outcome using structure signatures
 wanted=[]
 for n,b in docs(ed):
  try:d=json.loads(b)
  except (ValueError,UnicodeError):continue
  if not isinstance(d,dict) or set(d)!={'batch','start','context','pool','admissions','offered','builtin_pool','grant','declarations','program','selection'}:continue
  try:
   if d['context']['descriptors']['profile'] not in ('a3a-pair','a3b-pair','a4-pair'):continue
   if not isinstance(d["pool"],dict):continue
   ds=d['program']['definitions']
   forms={s[0]+(':'+s[1] if s[0]=='prim' else '') for f in ds.values() for s in f['sites'].values()}
   if sum(len(f['sites']) for f in ds.values())>40 or len(b)>12000:continue
   if not isinstance(d['grant'],dict) or not all(type(x)==int for x in d['grant'].values()):continue
  except (KeyError,TypeError,AttributeError,IndexError):continue
  sig=tuple(sorted(forms))+('rules',)*(any('rules' in f for f in ds.values()))+('schedule',)*isinstance(d['context']['schedule'],dict)+('tuple-pool',)*any(isinstance(v,list) for v in d['pool'].values())
  # prefer short sources with coverage
  wanted.append((len(b),n,d,sig))
 seen=set(); out=[]
 for _,n,d,s in sorted(wanted,key=lambda r:(r[0],r[1])):
  if s in seen:continue
  seen.add(s);out.append((n,d))
  if len(out)==48:break
 return out
def encode(d):return (json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode()
def variants(d):
 # Walk every reachable JSON container and value. Single local mutation.
 todo=[((),d)]
 while todo:
  path,x=todo.pop()
  if isinstance(x,(list,dict)):
   keys=list(x) if isinstance(x,dict) else range(len(x))
   for k in keys:
    todo.append((path+(k,),x[k]))
    yield path+(k,),'missing',None
   yield path,'extra',None
  for y in (None,True,[],{},12,'unknown-reference',-1,2**65):
   if type(y)==type(x) and y==x:continue
   mode='range' if type(y)==int and (y<0 or y>=2**64) else 'name' if y=='unknown-reference' else 'kind'
   yield path,mode,y
def change(d,path,mode,y):
 x=copy.deepcopy(d)
 if not path:
  if mode=='extra':
   x['unknown-extra']=None;return x
  return y
 cur=x
 for k in path[:-1]:cur=cur[k]
 k=path[-1]
 if mode=='missing':del cur[k]
 elif mode=='extra':
  if isinstance(cur[k],dict):cur[k]['unknown-extra']=None
  else:cur[k].append(None)
 else:cur[k]=y
 return x
def panel(ed):
 groups=collections.defaultdict(list); seen=set()
 for name,d in basic(ed):
  for path,mode,y in variants(d):
   x=change(d,path,mode,y);raw=encode(x);h=hashlib.sha256(raw).hexdigest()
   if h in seen:continue
   seen.add(h)
   # categorize top/deep and path's dictionary family; no outcomes used
   group=(str(path[0]) if path else 'root', min(4,len(path)),mode)
   groups[group].append((name,path,mode,y,raw))
 rng=random.Random(557)
 for g in groups.values():rng.shuffle(g)
 out=[]
 while len(out)<3300 and groups:
  for k in sorted(list(groups)):
   out.append(groups[k].pop())
   if not groups[k]:del groups[k]
   if len(out)==3300:break
 return out
def fresh(ed):
 # varying valid small arithmetic tree, unique inputs, source from public fixture envelope
 _,d=next((n,d) for n,d in basic(ed) if isinstance(d['pool'],dict))
 for i in range(250):
  x=copy.deepcopy(d);x.update(batch='dot557',start=f'{ed}-{i}',pool={'zero':0,'n':i+1},admissions={'h':'n'},offered=['h'],builtin_pool=[],grant={'W':10000,'C':10000},declarations=[],selection=['d','r',1])
  x['context']['schedule']='no-external-interruption'
  x['context']['descriptors']['profile']='a3b-pair' if ed=='e3' else 'a4-pair'
  op=['add','sub','compare']+(['mul','and','or','xor'] if ed=='e4' else [])
  rng=random.Random(i);sites={'r':['prim',rng.choice(op),['a','b']],'a':['local','d.p'],'b':['literal','zero']}
  for j in range(i%5):
   sites[f'a{j}'] = sites['a']; sites['a']=['prim',rng.choice(op),[f'a{j}',f'b{j}']];sites[f'b{j}']=['literal','zero']
  x['program']={'entry':'d','definitions':{'d':{'parameters':['p'],'sites':sites,'root':'r'}}}
  yield f'fresh-{i}',encode(x)
if __name__=='__main__':
 for ed in ['e3','e4']:
  a=panel(ed);print(ed,len(a),len(basic(ed)),len(docs(ed)),hashlib.sha256(b''.join(hashlib.sha256(z[-1]).digest() for z in a)).hexdigest())
