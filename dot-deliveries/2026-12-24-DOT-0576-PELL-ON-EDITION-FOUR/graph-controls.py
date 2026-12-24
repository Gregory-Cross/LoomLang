"""Exact Pell graph content controls and source mutants, adapted from bound 0572. Unmetered evaluator,
no native E4 admission or records claimed. Deterministic evaluator budget."""
import json,pathlib,sys,copy,hashlib
raw=pathlib.Path(sys.argv[1]).read_bytes()
d=json.loads(raw);D=d['program']['definitions'];assert d['program']['entry']=='main'
NONE=('option',0,());YES=('pell',0,())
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
  if 'root' in f:return ev(f['root'],env)
  for rule in f['rules']:
   assert len(rule['patterns'])==1 and len(args)==1
   p=rule['patterns'][0];v=args[0]
   if p[0]=='var' or (len(p)==4 and p[0]=='con' and type(v)==tuple and len(v)==3 and v[0]==p[1] and v[1]==p[2]):
    return ev(rule['body'],env)
  return NONE
 try:return call(name,vs,0),count
 except Cut as e:return ('CUT',str(e)),count

def q(d,x,y,mode,a0,rows):return (d,x,y,mode,a0,tuple(rows))
good=q(2,3,2,0,1,[(1,1,2)])
bad=[('mode',q(2,1,1,1,1,[(1,1,2)])),('square',q(4,0,0,0,2,[(2,1,4)])),('zero',q(0,1,1,0,0,[(0,1,0)])),('malformed row',q(2,3,2,0,1,[1])),('repeat',q(2,3,2,0,1,[(1,1,2),(1,1,2)])),('wrong parity',q(2,1,1,0,1,[(1,1,2)])),('second solution',q(2,17,12,0,1,[(1,1,2)]))]
print('source',hashlib.sha256(raw).hexdigest())
print('healthy',good,run(D,'main',(good,)));assert run(D,'main',(good,))[0]==YES
for tag,x in bad:
 h=run(D,'main',(x,))
 print('control',tag,x,h);assert h[0]!=YES and h[0][0]!='CUT'
# Actual graph mutations (not admitted or native runs); exact same content engine.
m=copy.deepcopy(D)
for k in ['s16','s20']:m['pair']['sites'][k][2]=0
x=bad[0][1];h=run(D,'main',(x,));w=run(m,'main',(x,));print('wrong-mode mutant',h,w);assert w[0]==YES!=h[0]
m=copy.deepcopy(D)
for k in ['s129','s189','s252','s312','s427','s487','s550','s610']:
 a=m['loop']['sites'][k][3];assert a[1][0]==1 and a[2][0]==2
 a[1][1]=a[2][1]
x=bad[4][1];h=run(D,'main',(x,));w=run(m,'main',(x,));print('repeated period mutant',h,w);assert w[0]==YES!=h[0]
m=copy.deepcopy(D)
a=m['finish']['sites']['s14'][3];a[2][1]=a[1][1]
x=bad[5][1];h=run(D,'main',(x,));w=run(m,'main',(x,));print('parity mutant',h,w);assert w[0]==YES!=h[0]
