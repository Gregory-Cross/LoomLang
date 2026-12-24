"""Six frozen source/semantic faults at exact program08. Unmetered evaluator,
no native E4 admission or records claimed. Deterministic evaluator budget."""
import json,pathlib,sys,copy,hashlib
raw=pathlib.Path(sys.argv[1]).read_bytes()
d=json.loads(raw);D=d['program']['definitions'];assert d['program']['entry']=='check'
NONE=('option',0,());YES=('prime',0,())
def val(k):
 v=d['pool'][k]
 if type(v)==int:return v
 if v[0]=='natural':return int(v[2][::-1],2)
 if v[0]=='tuple':return tuple(val(t) for t in v[1])
 return v[1],v[3],val(v[4])
def tup(v):return type(v)==tuple and not(v and isinstance(v[0],str))
def prim(op,a,b,wrong_zero=False):
 if type(a)!=int or type(b)!=int:return NONE
 if op=='compare':return 'order',0 if a<b else 1 if a==b else 2,()
 if op=='divmod':return (a//b,a%b) if b else NONE if wrong_zero else (0,a)
 return {'add':lambda:a+b,'sub':lambda:max(0,a-b),'mul':lambda:a*b,'and':lambda:a&b,'or':lambda:a|b,'xor':lambda:a^b,'shl':lambda:a<<b,'shr':lambda:a>>b}[op]()
class Cut(Exception):pass
def run(df,name,vs,limit=100_000):
 count=0
 def call(n,args,depth):
  nonlocal count
  if depth>64:raise Cut('depth64')
  f=df[n];env=dict(zip([n+'.'+p for p in f['parameters']],args,strict=True))
  def ev(s,e):
   nonlocal count
   count+=1
   if count>limit:raise Cut('step budget')
   x=f['sites'][s];k=x[0];r=lambda z:ev(z,e)
   if k=='local':return e[x[1]]
   if k=='literal':return val(x[1])
   if k=='let':return ev(x[2],{**e,n+'.'+s:r(x[1])})
   if k=='call':return call(x[1],tuple(r(z) for z in x[2]),depth+1)
   if k=='prim':return prim(x[1],*(r(z) for z in x[2]))
   if k=='tuple':return tuple(r(z) for z in x[1])
   if k=='length':
    v=r(x[1]);return len(v) if tup(v) else NONE
   if k=='get':
    v,i=r(x[1]),r(x[2]);return v[i] if tup(v) and type(i)==int and 0<=i<len(v) else NONE
   if k=='case':return x[1],x[2],r(x[3])
   if k=='case_of':
    v=r(x[1])
    if type(v)==tuple and len(v)==3 and v[0]==x[2]:
     for i,(j,c) in enumerate(x[3]):
      if v[1]==j:return ev(c,{**e,n+'.'+s+'.b'+str(i):v[2]})
    return r(x[4]) if x[4] is not None else NONE
   raise ValueError(k)
  return ev(f['root'],env)
 try:return call(name,vs,0),count
 except Cut as e:return ('CUT',str(e)),count
leaf=('pcert',0,())
node=lambda g,rows:('pcert',1,(g,tuple(rows)))
cert3=node(2,[(2,1,1,leaf)])
cert7=node(3,[(2,1,3,leaf),(3,1,2,cert3)])
question=lambda n,c:(n,('claim',0,c))
print('source',hashlib.sha256(raw).hexdigest())
print('zero divisor healthy',prim('divmod',13,0),'mutant',prim('divmod',13,0,True))
assert prim('divmod',13,0)!=(prim('divmod',13,0,True))
tests=[
 ('swap remainder','mmul','n6',['literal','zero'],'mmul',(3,4,7),()),
 ('left/right','powbin','n52',['prim','shl',['n53','n54']],'pow',(3,3,7),()),
 ('parity','powbin','n57',['prim','or',['n58','n59']],'pow',(3,2,7),()),
 ('recursive factor','rows','s127',['literal','true'],'check',(question(9,node(8,[(8,1,1,leaf)])),),('s128','s129')),
 ('order test','prime','s134',['literal','true'],'check',(question(4,node(2,[(3,1,1,cert3)])),),())
]
for tag,n,s,new,entry,args,delete in tests:
 m=copy.deepcopy(D);old=m[n]['sites'][s];m[n]['sites'][s]=new
 for x in delete:del m[n]['sites'][x]
 h,nh=run(D,entry,args);w,nw=run(m,entry,args)
 print(tag,n,s,'old',old,'new',new,'input',args,'healthy',h,nh,'mutant',w,nw,'distinct',h!=w)
 assert h!=w
print('healthy positive 7',run(D,'check',(question(7,cert7),)))
assert run(D,'check',(question(7,cert7),))[0]==YES
