"""Bound 0346 model, charge partition only; no evaluator/native invocation."""
import sys,json,csv,glob,gzip,base64,hashlib,collections,copy
from pathlib import Path
root=Path(sys.argv[1]); inp=root/'inputs/dot-deliveries'; out=root/'delivery'
def dir(n):return next(inp.glob('*-'+n+'-*'))
def read(n,f):return json.loads((dir(n)/f).read_text())
def lines(n,f):return [json.loads(s) for s in (dir(n)/f).read_text().splitlines()]
def tab(n,f):return list(csv.DictReader((dir(n)/f).open()))
sys.path.insert(0,str(dir('0346')))
from base_checker import PaperModel,Case,value_json,Tail
def tup(v):return tuple(map(tup,v)) if isinstance(v,list) else Case(v['case'][0],v['case'][1],tup(v['case'][2])) if isinstance(v,dict) else v
def zz(n):return Case('zrow',0 if n>=0 else 1,n if n>=0 else -n-1)
def linked(xs):
 r=()
 for x in reversed(list(xs)):r=(x,r)
 return r
def archive(n,name):
 a=next(x for x in read(n,'ARCHIVES.json')['archives'] if x['path']==name)
 raw=b''.join(base64.b64decode((dir(n)/x['path']).read_text()) for x in a['chunks'])
 assert hashlib.sha256(raw).hexdigest()==a['compressed_sha256']
 b=gzip.decompress(raw);assert len(b)==a['bytes'] and hashlib.sha256(b).hexdigest()==a['sha256']
 return json.loads(b) if name.endswith('.json') else [json.loads(s) for s in b.splitlines()]
def doc(n,f,payload):
 a=read(n,f);p=a.get('program',a);pool=copy.deepcopy(a.get('pool',{})); decl=dict(a.get('declarations',[]))
 decl.update(option=2,order=3,truth=2)
 decl.update({'0346':{'claim':2,'isomorphic':1,'nonisomorphic':1},'0348':{'shortest':1,'no-path':1,'unbounded':1},'0359':{'planar':3}}.get(n,{}))
 def decode(k):
  v=pool[k]
  if type(v)==int:return v
  return tuple(decode(i) for i in v[1]) if v[0]=='tuple' else Case(v[1],v[3],decode(v[4]))
 if not pool:
  pool={k:i for i,k in enumerate(['zero','one','two','three','four','five','six'])}
  pool.update(nine=9,ten=10,empty=['tuple',[]],none=['case','option',2,0,'empty'],false=['case','truth',2,0,'empty'],true=['case','truth',2,1,'empty'])
  for k in ('isomorphic','nonisomorphic','no-path','unbounded'):
   if k in decl:pool[k]=['case',k,1,0,'empty']
 by={decode(k):k for k in pool}
 def install(v):
  if v in by:return by[v]
  row=v if type(v)==int else ['case',v.name,decl[v.name],v.tag,install(v.payload)] if isinstance(v,Case) else ['tuple',[install(x) for x in v]]
  k='new'+str(len(pool));assert k not in pool;pool[k]=row;by[v]=k;return k
 if n=='0359':
  for k,v in [('pairs5',tuple((i,j) for i in range(5) for j in range(i+1,5))),('pairs33',tuple((i,j) for i in range(3) for j in range(3,6)))]:
   orig=install(v);pool[k]=pool[orig]
 label=install(payload)
 return {'program':p,'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':10**7,'C':10**7}}
class Meter(PaperModel):
 def __init__(self,d):
  super().__init__(d);self.bins=collections.defaultdict(lambda:[0,0,0]);self.args=collections.Counter();self.mul=[];self.target=None
 def invoke(self,d,args):
  while True:
   self.activations+=1;act=self.activations
   self.call_counts[d]=self.call_counts.get(d,0)+1
   f=self.program['definitions'][d]
   if 'root' in f:
    env={f'{d}.{p}':x for p,x in zip(f['parameters'],args,strict=True)}
    r=self.evaluate(d,f['root'],env,act,True)
   else:
    for i,rule in enumerate(f['rules']):
     env={}
     def mat(p,v):
      if p[0]=='var':env[f'{d}.r{i}.{p[1]}']=v;return True
      return isinstance(v,Case) and v.name==p[1] and v.tag==p[2] and (v.payload==() if not p[3] else mat(p[3][0],v.payload))
     if all(mat(p,v) for p,v in zip(rule['patterns'],args,strict=True)):
      r=self.evaluate(d,rule['body'],env,act,True);break
    else:raise AssertionError('unmatched')
   if isinstance(r,Tail):d,args=r.d,r.args
   else:return r
 def evaluate(self,d,s,env,act,tail=False):
  op,*a=self.program['definitions'][d]['sites'][s]
  if op=='call' and a[0]==self.target:
   xs=[self.evaluate(d,k,env,act) for k in a[1]]
   assert len(xs)==2 and all(type(x)==int and x>=0 for x in xs)
   old=(self.w,self.c,self.count)
   self.charge(d,s,act,'call.ordinary',1,0,())
   got=self.invoke(a[0],xs)
   assert got==xs[0]*xs[1],(a,xs,got)
   paid=[x-y for x,y in zip((self.w,self.c,self.count),old)]
   b,c=[max(1,x.bit_length()) for x in xs];p=max(1,(2*(b+c+2)).bit_length())
   new=[4*(b+c)+8*p+2*b*c,max(1,got.bit_length()),1]
   self.mul.append(dict(definition=d,site=s,x=xs[0],y=xs[1],old=paid,new=new))
   return got
  return super().evaluate(d,s,env,act,tail)
 def charge(self,d,s,a,row,w,c,result):
  assert self.count<350000
  k=(d,s,row);b=self.bins[k];b[0]+=w;b[1]+=c;b[2]+=1
  return super().charge(d,s,a,row,w,c,result)
items=[]
def add(n,key,d,old,native,source,graph):
 items.append((n,key,d,old,native,source,graph))
g=read('0346','GROUPS.json');data={r['id']:r for r in lines('0346','DATA.jsonl')};pr={r['id']:r for r in lines('0346','MODEL.jsonl')};act={r['id']:r for r in lines('0346','ACTUAL.jsonl')}
for key in ['C1-iso-0','C2-iso-1','C4-iso-0','C4-iso-1','C4--V4-1']:
 r=data[key];tag,x=r['claim'];payload=tup(g[r['A']]),tup(g[r['B']]),r['mode'],Case('claim',tag,tup(x))
 a=act.get(key);native=(*a['stdout']['paid'],a['stdout']['events']) if a and a['match'] else None
 add('0346',key,doc('0346','PROGRAM.json',payload),pr[key],native,'MODEL.jsonl + ACTUAL.jsonl','PROGRAM.json')
for r in read('0348','PANEL.json')['primary'][:6]:
 key=r['name'];p={r['name']:r for f in sorted(dir('0348').glob('runs/model-all-*.jsonl')) for r in map(json.loads,f.read_text().splitlines()) if 'name' in r}[key]
 add('0348',key,doc('0348','PROGRAM.json',tup(r['root'])),p,(p['W'],p['C'],p['E']),'runs/model-all-*.jsonl + REPORT all primary actual','PROGRAM.json')
t={int(r['d']):r for r in tab('0353','TABLE-ACTUAL.csv')};pp={r['key']:r for r in read('0353','PANEL.json')}
for d in [2,3,5,13,61,199]:
 key='positive-'+str(d);r=t[d];p=dict(zip('WCE',(int(r[k+'_plus']) for k in 'WCE')));a=tuple(int(r['actual_'+k+'_plus']) for k in 'WCE')
 add('0353',key,doc('0353','PROGRAM.json',tup(pp[key]['input'])),p,a,'TABLE-ACTUAL.csv','PROGRAM.json')
pr={r['id']:r for r in lines('0354','MODEL-R1.jsonl')};act={r['id']:r for f in ['NATIVE-8MB.jsonl','NATIVE-64MiB.jsonl'] for r in lines('0354',f) if r['passed']}
mat=lambda x:tuple(tuple(map(zz,r)) for r in x)
for key in ['P00','P01','P03','P05','P07','OB']:
 ob=key=='OB';c=next(r['certificate'] for r in read('0354','OBSTRUCTION.json' if ob else 'MATRICES.json') if r['id']==key)
 v=lambda k:tuple(map(zz,c[k]))
 payload=(c['m'],c['n'],mat(c['A']),v('b'),v('y'),zz(c['g']),v('q'),zz(c['t']),zz(c['r'])) if ob else (c['m'],c['n'],*(mat(c[k]) for k in ('A','D','U','Ui','V','Vi','B')),v('q'))
 f='PROGRAM-ob.json' if ob else 'PROGRAM-snf.json';add('0354',key,doc('0354',f,payload),pr[key],act.get(key,{}).get('paid'),'MODEL-R1.jsonl + NATIVE-*MiB.jsonl',f)
pr={r['key'].lower():r for r in archive('0359','PREDICTIONS.jsonl')};pp={r['key'].lower():r for r in archive('0359','PANEL.json')};act={r['graph'].lower():r for r in tab('0359','GRAPHS.csv')}
for key in ['tetrahedron','cube','octahedron','petersen','k5','k33']:
 r=act[key]; add('0359',key,doc('0359','PROGRAM.json',tup(pp[key]['input'])),pr[key],tuple(int(r['actual_'+k]) for k in 'WCE'),'GRAPHS.csv + archived PREDICTIONS.jsonl','PROGRAM.json')
pr={r['id']:r for r in lines('0360','MODEL.jsonl')}
for key in ['P00','P01','P02','P03','P04','P05','P06']:
 c=next(r['cert'] for r in read('0360','POLYNOMIALS.json') if r['id']==key);f=linked(map(zz,c['f']));k=c['kind']
 if k=='factor':a=Case('claim',0,(linked(map(zz,c['a'])),linked(map(zz,c['b']))))
 elif k=='eisenstein':a=Case('claim',1,(c['p'],c['shift']))
 else:a=Case('claim',2,linked([(r['p'],linked([linked(f) for f in r['factors']])) for r in c['rows']]))
 p=pr[key];add('0360',key,doc('0360','PROGRAM.json',(f,a)),p,tuple(p[k] for k in 'WCE'),'MODEL.jsonl + REPORT all positives actual','PROGRAM.json')
pr={r['key']:r for r in lines('0361','PROGRAMS-MODEL.jsonl')};act={r['key']:r for r in lines('0361','NATIVE-R1.jsonl')}
for key in ['harmonic','continued','two-equations','mixed']:
 f=key+'-START.json';d=read('0361',f);d['grant']={'W':10**7,'C':10**7}
 add('0361',key,d,pr[key],act[key]['actual'],'PROGRAMS-MODEL.jsonl + NATIVE-R1.jsonl',f)
assert len(items)==40,len(items)
with (out/'REWRITE-CASES.jsonl').open('w') as log,(out/'REWRITE-SITES.tsv').open('w') as sites:
 sites.write('card\tkey\tdefinition\tsite\trow\tW\tC\tE\n')
 for n,key,d,p,native,source,g in items:
  m=Meter(d);m.target='mul' if n=='0353' else 'nmul';status='MATCH'
  try:val=m.run();v=[m.w,m.c,m.count];want=[p[k] for k in 'WCE'];assert v==want,(v,want)
  except Exception as e:status=repr(e);val=None;v=[m.w,m.c,m.count];want=[p[k] for k in 'WCE']
  row=dict(card=n,key=key,source=source,graph=g,graph_sha=hashlib.sha256(json.dumps(d['program'],sort_keys=True,separators=(',',':')).encode()).hexdigest(),price=v,expected=want,prior_native=native,result=value_json(val),status=status,calls=m.call_counts)
  totalold=[sum(x['old'][i] for x in m.mul) for i in range(3)];totalnew=[sum(x['new'][i] for x in m.mul) for i in range(3)];row.update(multiplications=len(m.mul),removed=totalold,added=totalnew,hypothetical=[v[i]-totalold[i]+totalnew[i] for i in range(3)],multiply=m.mul if key in ('positive-2','P07','harmonic') else []);print(n,key,status,v,want,flush=True);log.write(json.dumps(row)+'\n')
  for (name,s,r),(w,c,e) in sorted(m.bins.items()):sites.write(f'{n}\t{key}\t{name}\t{s}\t{r}\t{w}\t{c}\t{e}\n')
