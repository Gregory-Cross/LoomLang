import hashlib,json,pathlib,sys,random,copy,collections
D=pathlib.Path(__file__).resolve().parent;Q=D.parent
p=next((Q/'inputs/dot-deliveries').glob('*0344*'))/'model.py'
sys.path.insert(0,str(p.parent))
from model import Model
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def children(a):
 t=a[0]
 if t in ('call','prim'):return a[2]
 if t=='tuple':return a[1]
 if t=='case':return [a[3]]
 if t=='length':return [a[1]]
 if t=='get' or t=='let':return a[1:]
 if t=='case_of':return [a[1]]+[b for j,b in a[3]]+([a[4]] if a[4] is not None else [])
 return []
def size_r(sites,k):
 a=sites[k];t=a[0]
 if t in ('literal','local'):return 1
 if t=='let':return max(size_r(sites,a[1]),1+size_r(sites,a[2]))
 if t=='case_of':return max([1,size_r(sites,a[1])]+[1+size_r(sites,b) for j,b in a[3]]+([size_r(sites,a[4])] if a[4] is not None else []))
 return max([1]+[i+size_r(sites,b) for i,b in enumerate(children(a))])
def pvars(p):return 1 if p[0]=='var' else sum(map(pvars,p[3]))
def frame(d):
 p=len(d['parameters']);s=d['sites']
 return 1+p+(size_r(s,d['root']) if 'root'in d else max(sum(map(pvars,r['patterns']))+size_r(s,r['body'])for r in d['rules']))
class FModel(Model):
 def room(self,d):
  x=frame(self.defs[d]);assert x==super().room(d);return x
class UModel(Model):
 def room(self,d):return 1
class Build:
 def __init__(self,d,rg):self.d=d;self.rg=rg;self.s={};self.n=0
 def fresh(self):self.n+=1;return 's'+str(self.n)
 def put(self,a,name=None):
  k=name or self.fresh();assert k not in self.s;self.s[k]=a;return k
 def read(self,x='p'):return self.put(['local',self.d+'.'+x])
 def literal(self,x='one'):return self.put(['literal',x])
 def tuple(self,cs):return self.put(['tuple',cs])
 def call(self,d,cs):return self.put(['call',d,cs])
 def let(self,init,body):
  k=self.fresh();b=body(k);return self.put(['let',init,b],k)
 def defn(self,root,params=['p']):return dict(parameters=params,sites=self.s,root=root)
def doc(i,g):
 family=i//400;n=i%400;r=random.Random(452091+i*17)
 pool={'zero':0,'one':1,'two':2,'empty':['tuple',[]],'some':['case','option',2,1,'one']}
 b=Build('main',r);defs={}
 if family==0:
  cs=[]
  for j in range(r.randrange(1,17)):
   if r.randrange(3)==0:cs.append(b.tuple([b.read() for _ in range(r.randrange(0,6))]))
   else:cs.append(b.read())
  root=b.tuple(cs);inp='one'
 elif family==1:
  count=r.randrange(1,9)
  def mk(k,names):
   if k==0:return b.tuple([b.read(r.choice(names)) for _ in range(r.randrange(1,7))])
   a=b.tuple([b.read(r.choice(names)) for _ in range(r.randrange(1,9))])
   return b.let(a,lambda v:mk(k-1,names+[v]))
  root=mk(count,['p']);inp='one'
 elif family==2:
  a=r.randrange(1,9);h=Build('help',r);hroot=h.tuple([h.read('p'+str(r.randrange(a))) for _ in range(r.randrange(1,6))]);defs['help']=h.defn(hroot,['p'+str(j) for j in range(a)])
  k=Build('mid',r);kroot=k.call('help',[k.read() for _ in range(a)]);defs['mid']=k.defn(kroot)
  cs=[b.read() for _ in range(r.randrange(0,8))]+[b.call('mid',[b.read()])];root=b.tuple(cs);inp='one'
 elif family==3:
  steps=r.randrange(1,20);previous='zero'
  for j in range(steps):
   s='chain'+str(j);pool[s]=['case','option',2,1,previous];previous=s
  inp=previous;subject=b.read();arm=b.fresh();x=b.read(arm+'.b0');c=b.call('main',[x]);branch=c if n%2==0 else b.tuple([c])
  root=b.put(['case_of',subject,'option',[[1,branch]],b.literal('zero')],arm)
 else:
  inp=r.choice(['some','one','empty']);f=Build('rulefun',r)
  # First patterned case succeeds for option.1, second variable catches others.
  q=f.read('r0.x');root1=f.tuple([q]+[f.read('r0.x') for _ in range(r.randrange(1,8))])
  y=f.read('r1.y');a=f.fresh();v=f.read(a+'.b0');arm=f.tuple([v,f.read('r1.y')]);elsebody=f.literal('zero');root2=f.put(['case_of',y,'option',[[0,arm]],elsebody],a)
  defs['rulefun']=dict(parameters=['hidden'],sites=f.s,rules=[dict(patterns=[['con','option',1,[['var','x']]]],body=root1),dict(patterns=[['var','y']],body=root2)])
  root=b.call('rulefun',[b.read()])
 defs['main']=b.defn(root)
 W=0 if n%37==0 else (r.randrange(1,15) if n%31==0 else 10000)
 C=0 if n%29==0 else 10000;L=r.randrange(0,33)
 return dict(pool=pool,declarations=[],admissions={'input':inp},offered=['input'],grant=dict(W=W,C=C,L=L),program=dict(entry='main',definitions=defs),selection=None,context={'schedule':'no-external-interruption'})
def projection(z):
 e=z['events'][-1] if z['events'] else None
 return dict(outcome=z['outcome'],value=z['value'],peak=z['peak'],paid=z['paid'],n=len(z['events']),last=None if e is None else e['site'])
def event_semantics(e):return (e['site'],e['row'],e['operands'],e['quote'],e['outcome'])
def run():
 counts=collections.Counter()
 for i in range(2000):
  d=doc(i,None);F=FModel(copy.deepcopy(d)).run();U=UModel(copy.deepcopy(d)).run();a=F['events'];b=U['events'];k=0
  while k<min(len(a),len(b)) and event_semantics(a[k])==event_semantics(b[k]):k+=1
  same=(k==len(a)==len(b) and F['outcome']==U['outcome'] and F['value']==U['value'] and F['paid']==U['paid'])
  if same:status='same'
  elif k<min(len(a),len(b)) and a[k]['site']==b[k]['site'] and a[k]['quote']==b[k]['quote'] and a[k]['outcome']=='live' and b[k]['outcome']=='paid':status='F-earlier-live'
  else:status='unexpected'
  row=dict(id=i,family=i//400,sha256=sha(canonical(d)),grant=d['grant'],frames={n:frame(x)for n,x in d['program']['definitions'].items()},F=projection(F),U=projection(U),prefix=k,status=status,first_difference=None if same else [a[k] if k<len(a) else None,b[k] if k<len(b) else None])
  print(json.dumps(row,separators=(',',':'),sort_keys=True),flush=True);counts[(i//400,status)]+=1
  assert status!='unexpected',row
  assert F['outcome']!='model-bound' and U['outcome']!='model-bound'
 print(counts,file=sys.stderr)
if __name__=='__main__':run()
