"""Frozen generated resolved documents and malformed contrasts; no native execution."""
import random,json,pathlib,hashlib,sys
Q=pathlib.Path(sys.argv[1]);rng=random.Random(37820261223)
def start(id,defs,profile='a3b-pair',grant=None,selection=None,schedule='no-external-interruption'):
 return dict(batch='DOT0378',start=id,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K',hash='H',profile=profile),export='b',program='P',schedule=schedule,scope='serial-root'),pool={'n':2,'z':0,'o':1,'empty':['tuple',[]]},admissions={'h':'n'},offered=['h'],grant=grant or {'W':100000,'C':100000},declarations={},program={'entry':'d','definitions':defs},selection=selection or ['d','entry',1],builtin_pool=[])
def tree(depth,mode):
 sites={};count=0
 def emit(k,env):
  nonlocal count
  n='s'+str(count);count+=1
  if k==0:
   a=['local',rng.choice(env)] if rng.randrange(2) else ['literal',rng.choice(['n','z','o','empty'])]
  else:
   op=rng.choice(['let','tuple','case','prim','get','length','local','literal'])
   if op=='let':a=['let',emit(k-1,env),emit(k-1,env+['d.'+n])]
   elif op=='tuple':a=['tuple',[emit(k-1,env)for _ in range(rng.randrange(3))]]
   elif op=='case':a=['case','option',rng.randrange(2),emit(k-1,env)]
   elif op=='prim':a=['prim',rng.choice(['add','sub','compare']),[emit(k-1,env),emit(k-1,env)]]
   elif op=='get':a=['get',emit(k-1,env),emit(0,env)]
   elif op=='length':a=['length',emit(k-1,env)]
   elif op=='local':a=['local',rng.choice(env)]
   else:a=['literal',rng.choice(['n','z','o','empty'])]
  sites[n]=a;return n
 root=emit(depth,['d.p'])
 return {'d':{'parameters':['p'],'root':root,'sites':sites}}
def chain(n):
 s={};root='r'
 for j in range(n):
  s['l'+str(j)]=['let','v'+str(j),'l'+str(j+1) if j+1<n else 'r']
  s['v'+str(j)]=['local','d.p']
 s['r']=['local','d.p'];return {'d':{'parameters':['p'],'root':'l0' if n else root,'sites':s}}
def make_family(kind,n):
 if kind=='lets':defs=chain(n)
 elif kind=='tuples':
  s={f't{j}':['tuple',[f't{j+1}']] for j in range(n)};s[f't{n}']=['local','d.p'];defs={'d':{'parameters':['p'],'root':'t0','sites':s}}
 elif kind=='definitions':
  defs={'d':{'parameters':['p'],'root':'r','sites':{'r':['local','d.p']}}}
  for j in range(n):
   name=f'f{j}';defs[name]={'parameters':['p'],'root':'r','sites':{'r':['local',name+'.p']}}
  # Actual runtime path calls last definition, whose body uses only its parameter; all written definitions decoded/validated.
  defs['d']['sites']={'r':['call',f'f{n-1}',['a']],'a':['local','d.p']}
 elif kind=='rules':
  # Distinct heads: choice option count not enough, custom choice count n+1; subject must match last variable.
  defs={'d':{'parameters':['p'],'root':'r','sites':{'a':['local','d.p'],'r':['call','f',['a']]}}}
  rules=[{'patterns':[['con','choice',j,[]]],'body':f'r{j}'} for j in range(n)]+[{'patterns':[['var','v']],'body':'last'}]
  sites={f'r{j}':['literal','o'] for j in range(n)};sites['last']=['local',f'f.r{n}.v']
  defs['f']={'parameters':['p'],'rules':rules,'sites':sites}
 elif kind=='branches':
  s={'subject':['case','choice',n-1,'payload'],'payload':['local','d.p'],'r':['case_of','subject','choice',[[j,f'b{j}']for j in range(n)],None]}
  s.update({f'b{j}':['literal','o']for j in range(n)});defs={'d':{'parameters':['p'],'root':'r','sites':s}}
 elif kind=='long-record':
  s={'r':['tuple',[f'v{j}'for j in range(n)]]};s.update({f'v{j}':['local','d.p']for j in range(n)});defs={'d':{'parameters':['p'],'root':'r','sites':s}}
 else:raise ValueError(kind)
 d=start(f'{kind}-{n}',defs)
 if kind in ('rules','branches'):d['declarations']={'choice':n if kind=='branches'else n+1}
 return d
def encode(d):return json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
out=Q/'draw';out.mkdir(exist_ok=True)
p=out/'panel.jsonl'
with p.open('w') as f:
 for j in range(3000):
  k=j%12;id=f'R{j:04}';defs=tree(rng.randrange(1,5),k);d=start(id,defs,profile='a3a-pair' if j%5==0 else 'a3b-pair');s=defs['d']['sites'];root=defs['d']['root'];tag='valid'
  if k==1:d['grant']={'W':0,'C':100};tag='work-stop'
  if k==2:d['grant']={'W':100000,'C':0};tag='construction-stop'
  if k==3:d['selection']=['d','unknown',1];tag='unknown-selection'
  if k==4:d['selection']=['d','entry',0];tag='visit-zero'
  if k==5:d['context']['schedule']={'selection':['d','entry',1],'after':'commit','cause':'planned'};tag='planned-stop'
  if k==6:s[root]=['local','d.unknown'];tag='unknown-binder'
  if k==7:s[root]=['length','unknown'];tag='unknown-site'
  if k==8:
   s[root]=['tuple',['shared','shared']];s['shared']=['local','d.p'];tag='two-parents'
  if k==9:d['program']['definitions']['d']['parameters']=['p','p'];tag='duplicate-binder'
  if k==10:
   s[root]=['call','unknown',['arg']];s['arg']=['local','d.p'];tag='unknown-definition'
  if k==11:
   d['context']['schedule']={'selection':['d','entry',1],'after':'before-quote','cause':'planned'};tag='planned-before'
  b=encode(d)
  # additionally explicit duplicate JSON member 60 draws (valid spelling, same values)
  if j%50==0:
   b=b.replace(b'"batch":"DOT0378"',b'"batch":"DOT0378","batch":"DOT0378"',1);tag='duplicate-json-member'
  f.write(json.dumps(dict(id=id,tag=tag,wire=b.decode(),sha256=hashlib.sha256(b).hexdigest()),ensure_ascii=False)+'\n')
with (out/'families.jsonl').open('w') as f:
 for kind in ('lets','tuples','definitions','rules','branches','long-record'):
  for n in (50,100,200,400,800,1600,3200,4000):
   d=make_family(kind,n);b=encode(d)
   f.write(json.dumps(dict(id=d['start'],family=kind,n=n,wire=b.decode(),sha256=hashlib.sha256(b).hexdigest()),ensure_ascii=False)+'\n')
print('drawn3000 families48')
