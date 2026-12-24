"""Independent reader of source JSON for the printer protocol. It imports no generator."""
import json,sys
def unique(pairs):
 out={}
 for k,v in pairs:
  if k in out:raise ValueError('duplicate')
  out[k]=v
 return out
doc=json.load(open(sys.argv[1],encoding='utf8'),object_pairs_hook=unique);prog=doc['program'];D=prog['definitions'];N=list(D)
if isinstance(doc['declarations'],dict):doc['declarations']=list(doc['declarations'].items())
C=dict([('option',2),('order',3),('truth',2)]+[tuple(x) for x in doc['declarations']])
if isinstance(doc['declarations'],dict):doc['declarations']=list(doc['declarations'].items())
out=[]
def row(*xs):
 out.append(b''.join(str(len(z)).encode()+b':'+z for z in (str(x).encode('utf8') for x in xs))+b'\n')
def val(r):
 v=doc['pool'][r]
 if type(v)==int:row('nat',v)
 elif v[0]=='natural':row('nat',sum((c=='1')<<i for i,c in enumerate(v[2])))
 elif v[0]=='tuple':
  row('tuple',len(v[1]))
  for k in v[1]:val(k)
 else:_,n,k,j,p=v;assert C[n]==k;row('case',n,k,j);val(p)
def pat(p,bs):
 if p[0]=='var':row('var');bs.append(p[1])
 else:
  _,n,j,children=p;row('con'+str(len(children)),n,C[n],j)
  for v in children:pat(v,bs)
def walk(d,k,e):
 a=D[d]['sites'][k];o=a[0];h=(d,k,o)
 if o=='local':row(*h,e.index(a[1]))
 elif o=='literal':row(*h);val(a[1])
 elif o=='let':row(*h);walk(d,a[1],e);walk(d,a[2],[d+'.'+k]+e)
 elif o=='call':row(*h,N.index(a[1]),len(a[2]));[walk(d,z,e) for z in a[2]]
 elif o=='tuple':row(*h,len(a[1]));[walk(d,z,e) for z in a[1]]
 elif o=='case':row(*h,a[1],C[a[1]],a[2]);walk(d,a[3],e)
 elif o=='case_of':
  _,sub,n,arms,other=a;row(*h,n,C[n],len(arms),int(other is not None));walk(d,sub,e)
  for i,(j,t) in enumerate(arms):row('arm',j);walk(d,t,[d+'.'+k+'.b'+str(i)]+e)
  if other is not None:walk(d,other,e)
 elif o=='prim':row(*h,a[1]);[walk(d,z,e) for z in a[2]]
 elif o in ('length','get'):row(*h);[walk(d,z,e) for z in a[1:]]
 else:raise ValueError(o)
row('entry',N.index(prog['entry']),len(doc['declarations']),len(D))
for n,k in doc['declarations']:row('declared',n,k)
for n,d in D.items():
 row('definition',n,len(d['parameters']))
 if 'root'in d:row('plain');walk(n,d['root'],[n+'.'+p for p in d['parameters']])
 else:
  row('ruled',len(d['rules']))
  for i,r in enumerate(d['rules']):
   names=[];row('rule',len(r['patterns']))
   for p in r['patterns']:pat(p,names)
   walk(n,r['body'],[n+'.r'+str(i)+'.'+p for p in names])
sys.stdout.buffer.write(b''.join(out))
