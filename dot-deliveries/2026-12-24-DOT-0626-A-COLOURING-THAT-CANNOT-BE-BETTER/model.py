"""Independent direct evaluator of the resolved graph for this subset; explicit exact E4 tariff equations."""
import json, pathlib, sys
def bits(n):return max(1,n.bit_length()) if type(n) is int else 1
def metered(program,data):
 defs=program['program']['definitions'];pool=program['pool'];paid=[1,0];count=1
 def pay(w,c=0):
  nonlocal count
  count+=1;paid[0]+=w;paid[1]+=c
 def prim(op,x,y):
  a,b=bits(x),bits(y);p=bits(2*(a+b+2));m=max(a,b)
  if type(x) is not int or type(y) is not int:pay(a+b+1);return None
  if op=='compare':pay(a+b+4+4*p+(2*m if a==b else 0),2);return ('order',0 if x<y else 1 if x==y else 2)
  if op=='sub':v=max(x-y,0);pay(a+b+a+4*p+2*(m+1),bits(v));return v
  if op=='and':v=x&y;r=min(a,b);pay(a+b+2*r+4*p+1,bits(v));return v
  if op=='shr':
   v=x>>y;near=b<=bits(a);low=0 if b==1 else 2**(b-1);r=max(1,a-low) if near else 1
   pay(a+b+r+4*bits(2*(a+2))+(b+r if near else 1),max(1,a-y));return v
  raise ValueError(op)
 def fn(name,args):
  d=defs[name];env=dict(zip([name+'.'+p for p in d['parameters']],args))
  if 'rules' in d:
   for r in d['rules']:
    pat=r['patterns'][0];a=args[0]
    if pat[0]=='con' and a==(pat[1],pat[2]):return ev(name,d,r['body'],env)
    if pat[0]=='var':return ev(name,d,r['body'],env|{name+'.'+pat[1]:a})
   raise ValueError('no rule')
  return ev(name,d,d['root'],env)
 def ev(name,d,site,env):
  a=d['sites'][site];t=a[0];f=lambda x:ev(name,d,x,env)
  if t=='local':pay(1);return env[a[1]]
  if t=='literal':pay(1);return pool[a[1]]
  if t=='prim':return prim(a[1],*[f(x) for x in a[2]])
  if t=='call':
   vs=[f(x) for x in a[2]];pay(1);return fn(a[1],vs)
  if t=='get':
   x,y=f(a[1]),f(a[2])
   if isinstance(x,list) and type(y) is int and y<len(x):pay(2+bits(y));return x[y]
   pay(bits(x)+bits(y)+1);return None
  if t=='length':
   x=f(a[1])
   if isinstance(x,list):pay(1+bits(len(x)),bits(len(x)));return len(x)
   pay(bits(x)+1);return None
  if t=='let':return ev(name,d,a[2],env|{name+'.'+site:f(a[1])})
  if t=='case_of':
   x=f(a[1])
   if not isinstance(x,tuple) or x[0]!=a[2]:return None
   for i,(tag,b) in enumerate(a[3]):
    if x[1]==tag:return ev(name,d,b,env|{name+'.'+site+'.b'+str(i):[]})
   return f(a[4]) if a[4] is not None else None
  raise ValueError(t)
 result=fn(program['program']['entry'],[data]);return result,paid,count
if __name__=='__main__':
 d=pathlib.Path(sys.argv[1]);panel=json.load(open(sys.argv[2]))['records'];models={f:json.loads((d/(f+'.json')).read_text()) for f in ('packed','plain')}
 from collections import Counter
 bad=[];counts=Counter()
 for row in panel:
  got,price,events=metered(models[row['format']],row['data']);counts[got]+=1
  if got!=row['expected']:bad.append((row['name'],row['format'],got,row['expected']))
 print(json.dumps({'records':len(panel),'matched':len(panel)-len(bad),'counts':dict(counts),'bad':bad}));assert not bad
