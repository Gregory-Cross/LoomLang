"""Independent document/tree audit and uncached interpreter; only delivered JSON used."""
import json, pathlib, hashlib
P=pathlib.Path(__file__).parent
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def width(v):return max(1,v.bit_length())
def run(doc):
 pp=doc['program'];defs=pp['definitions'];pool=doc['pool']
 values={}
 def val(label):
  if label in values:return values[label]
  x=pool[label]
  if type(x)==int:v=x
  elif x[0]=='tuple':v=tuple(val(y) for y in x[1])
  else:v=(x[1],x[2],x[3],val(x[4]))
  values[label]=v;return v
 for key in pool:val(key)
 assert len(set(values.values()))==len(values)
 def visit(f,site,scope,used):
  assert site not in used;used.add(site)
  x=defs[f]['sites'][site];k=x[0]
  if k=='local':assert x[1] in scope
  elif k=='literal':assert x[1] in pool
  elif k=='call':
   assert x[1] in defs and len(x[2])==len(defs[x[1]]['parameters'])>0
   for c in x[2]:
    assert defs[f]['sites'][c][0] not in ('let','case_of')
    visit(f,c,scope,used)
  elif k=='let':visit(f,x[1],scope,used);visit(f,x[2],scope|{f+'.'+site},used)
  elif k=='case_of':
   assert x[2]=='order' and sorted(j for j,_ in x[3])==[0,1,2] and x[4] is None
   visit(f,x[1],scope,used)
   for j,(_,c) in enumerate(x[3]):visit(f,c,scope|{f+'.'+site+'.b'+str(j)},used)
  else:
   cs=x[2] if k=='prim' else x[1:]
   assert k in ('prim','get','length')
   for c in cs:
    while defs[f]['sites'][c][0]=='let':c=defs[f]['sites'][c][2]
    assert defs[f]['sites'][c][0]!='case_of'
   for c in cs:visit(f,c,scope,used)
 for f,y in defs.items():
  used=set();visit(f,y['root'],{f+'.'+p for p in y['parameters']},used)
  assert used==set(y['sites'])
 # Count actual paid events one at a time; no cache, no sharing with program.py.
 totals=[1,0,1]
 def pay(w,c):
  totals[0]+=w;totals[1]+=c;totals[2]+=1
 def ev(f,s,env):
  node=defs[f]['sites'][s];k=node[0]
  if k=='literal':pay(1,0);return val(node[1])
  if k=='local':pay(1,0);return env[node[1]]
  if k=='let':
   x=ev(f,node[1],env);return ev(f,node[2],env|{f+'.'+s:x})
  if k=='call':
   args=[ev(f,c,env) for c in node[2]];pay(1,0)
   target=node[1];d=defs[target];en={target+'.'+p:x for p,x in zip(d['parameters'],args)}
   return ev(target,d['root'],en)
  if k=='case_of':
   x=ev(f,node[1],env);return ev(f,node[3][x][1],env)
  if k=='get':
   t=ev(f,node[1],env);i=ev(f,node[2],env);assert i<len(t);pay(width(i)+2,0);return t[i]
  if k=='length':
   t=ev(f,node[1],env);z=len(t);pay(width(z)+1,width(z));return z
  assert k=='prim'
  x,y=(ev(f,c,env) for c in node[2]);a,b=width(x),width(y);m=max(a,b)
  p=width((a+b+2)*2)
  if node[1]=='compare':
   pay(a+b+4+4*p+(2*m if a==b else 0),2);return int(x>=y)+int(x>y)
  if node[1]=='add':z=x+y;w=a+b+3*m+3+4*p
  else:assert node[1]=='sub';z=max(x-y,0);w=2*a+b+2*m+2+4*p
  pay(w,width(z));return z
 f=pp['entry'];assert len(defs[f]['parameters'])==1
 inp=val(doc['admissions'][doc['offered'][0]])
 result=ev(f,defs[f]['root'],{f+'.'+defs[f]['parameters'][0]:inp})
 assert result==11 and totals[:2]==[doc['grant']['W'],doc['grant']['C']]
 return len(defs),sum(len(x['sites']) for x in defs.values()),max(len(x['sites']) for x in defs.values()),totals
results=json.loads((P/'RESULTS.json').read_bytes());n4=results[4]
for p in sorted(P.glob('START-*.json')):
 b=p.read_bytes();assert b.count(b'\n')==1 and b[-1:]==b'\n' and len(b)<8000000
 d=json.loads(b);n,s,maxs,totals=run(d);f=d['program']['entry']
 assert totals==[n4[f][k] for k in ('W','C','paid')]
 print(f,n,s,maxs,totals,'PASS')
# Independently verify public input digests, exact path lists.
binding=json.loads((P/'INPUT_BINDINGS.json').read_bytes())
for row in binding['files']:assert hashlib.sha256((P.parent/'inputs'/row['path']).read_bytes()).hexdigest()==row['sha256']
print('input hashes',len(binding['files']))
