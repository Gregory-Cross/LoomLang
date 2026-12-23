"""Frozen independent host mathematical oracle and resolved-program interpreter.
Counts are AST evaluations and primitive invocations, not Loom debits."""
import json,math,sys,pathlib,collections,time,resource
import make,pratt
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
D=pathlib.Path(__file__).resolve().parent;Q=D.parent
def oracle(n,rows):
 prior=[2]
 for p,a,refs in rows:
  if p<=prior[-1]:return ('no_prior',(n,p))
  if not 1<a<p:return ('no_witness',(n,p))
  if pow(a,p-1,p)!=1:return ('no_power',(n,p))
  prod=1;last=-1
  for ref in refs:
   if not last<=ref<len(prior) or ref<0:return ('no_prior',(n,p))
   q=prior[ref];prod*=q
   if prod>p-1:return ('no_factorization',(n,p))
   if ref!=last:
    if (p-1)%q:return ('no_factorization',(n,p))
    if pow(a,(p-1)//q,p)==1:return ('no_order',(n,p))
   last=ref
  if prod!=p-1:return ('no_factorization',(n,p))
  prior.append(p)
 return ('prime',n) if prior[-1]==n else ('no_target',(n,prior[-1]))
class Run:
 def __init__(self,doc,cap=4_000_000,seconds=60):
  self.doc=doc;self.defs=doc['program']['definitions'];self.values={};self.count=collections.Counter();self.cap=cap;self.deadline=time.monotonic()+seconds;self.peak=0;self.depth=0
 def get(self,ref):
  if ref not in self.values:
   x=self.doc['pool'][ref]
   self.values[ref]=x if isinstance(x,int) else tuple(self.get(i) for i in x[1]) if isinstance(x[1],list) else ('named',x[1],x[3],self.get(x[4]))
  return self.values[ref]
 def call(self,name,args):
  self.depth+=1;self.peak=max(self.peak,self.depth)
  try:
   while True:
    d=self.defs[name];env={name+'.'+p:a for p,a in zip(d['parameters'],args)}
    r=self.eval(name,d['root'],env,True)
    if not (isinstance(r,tuple) and len(r)==2 and r[0]=='tail'):return r
    args=r[1];self.count['self_tail']+=1
  finally:self.depth-=1
 def eval(self,name,site,env,tail=False):
  c=self.count;c['sites']+=1
  if c['sites']>self.cap or (c['sites']%1024==0 and time.monotonic()>self.deadline):raise TimeoutError('AST cap')
  s=self.defs[name]['sites'][site];op=s[0]
  e=lambda x:self.eval(name,x,env)
  if op=='literal':return self.get(s[1])
  if op=='local':return env[s[1]]
  if op=='let':
   v=e(s[1]);new=dict(env);new[name+'.'+site]=v
   return self.eval(name,s[2],new,tail)
  if op=='tuple':return tuple(e(x) for x in s[1])
  if op=='get':
   a=e(s[1]);i=e(s[2]);return a[i]
  if op=='length':return len(e(s[1]))
  if op=='case':return (s[1],e(s[3]))
  if op=='case_of':
   v=e(s[1]);assert v[0]=='order';tag=v[1];chosen=dict(s[3]).get(tag,s[4]);assert chosen is not None
   return self.eval(name,chosen,env,tail)
  if op=='call':
   args=[e(x) for x in s[2]];c['call']+=1
   if tail and s[1]==name:return ('tail',args)
   return self.call(s[1],args)
  assert op=='prim',s
  a,b=map(e,s[2]);p=s[1];c[p]+=1
  if p=='compare':return ('order',0 if a<b else 2 if a>b else 1)
  if p=='sub':return max(0,a-b)
  if p=='add':return a+b
  if p=='mul':return a*b
  if p=='shr':return a>>b
  if p=='and':return a&b
  if p=='divmod':return divmod(a,b) if b else (0,a)
  raise ValueError(p)
 def run(self):return self.call('entrypoint',[self.get(self.doc['admissions']['input'])])
def generate():
 pos=[]
 for n in (2,3,5,1009):pos.append((f'prime-{n}',n,make.make_checked(n)))
 for digits in (20,50,100,200):
  n,rs,meta=pratt.make_large(digits);pos.append((f'prime-{digits}digits',n,rs))
  (D/f'certificate-{digits}.json').write_text(json.dumps({'target':n,'rows':rs,'construction':meta})+'\n')
 neg=[]
 for i,n in enumerate([3,5,7,11,13,17,19,23,29,31]):
  rs=make.make_checked(n);p,a,refs=rs[-1]
  for tag,target,rr in [('target',n+1,rs),('witness',n,rs[:-1]+[(p,1,refs)]),('drop',n,rs[:-1]+[(p,a,refs[:-1])]),('future',n,rs[:-1]+[(p,a,tuple([*refs,len(rs)+1]))])]:
   neg.append((f'wrong-{i}-{tag}',target,rr))
 for n in [4,6,8,9,15,21,25,35,341,561]:
  fs=pratt.factors(n-1);earlier={}
  for q in set(fs):
   for p,a,refs in make.make_checked(q):
    # recover factors before remapping from nested DAG
    pass
   rr=make.make_checked(q);vals=[2]+[x[0] for x in rr]
   for p,a,refs in rr:earlier[p]=(a,[vals[j] for j in refs])
  ids={p:i for i,p in enumerate([2]+sorted(earlier))}
  rs=[(p,earlier[p][0],tuple(sorted(ids[q] for q in earlier[p][1]))) for p in sorted(earlier)]
  rs.append((n,2,tuple(sorted(ids[q] for q in fs))))
  neg.append((f'composite-{n}',n,rs))
 neg.append(('reader-altered-5',5,[(5,4,[0,0])]))
 return pos,neg
if __name__=='__main__':
 (Q/'starts').mkdir(exist_ok=True)
 pos,neg=generate()
 for name,n,rs in pos+neg:
  expected=oracle(n,rs)
  assert expected[0]==('prime' if (name,n,rs) in pos else expected[0]) and ((expected[0]=='prime')==((name,n,rs) in pos)),name
  row={'name':name,'target':n,'expected':expected,'certificate_rows':len(rs),'factor_references':sum(len(x[2]) for x in rs)}
  for before in (True,False):
   doc=make.build(n,rs,name,before);run=Run(doc);x=run.run();assert x==expected,(name,x,expected)
   row['before' if before else 'after']={'value':x,'counts':dict(run.count),'definition_depth':run.peak}
  raw=make.encode(doc);(Q/'starts'/(name+'.json')).write_bytes(raw)
  import hashlib;row['input_sha256']=hashlib.sha256(raw).hexdigest()
  print(json.dumps(row,separators=(',',':')),flush=True)
