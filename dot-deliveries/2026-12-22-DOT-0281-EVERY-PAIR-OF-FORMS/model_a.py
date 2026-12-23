"""Recursive direct raw-document interpreter, normalized paper receipts."""
from collections import Counter
class Halt(Exception):
 def __init__(self,why,detail=None):self.why=why;self.detail=detail
def bits(v):return max(1,v.bit_length())
def h(v):return bits(v) if type(v)==int else 1
EMPTY=('t',);NONE=('c','option',0,EMPTY)
def reject(doc):
 D=doc['program']['definitions'];seen=set();todo=['main']
 while todo:
  d=todo.pop()
  if d in seen:continue
  seen.add(d);v=D[d];S=v['sites'];todo2=[v['root']] if 'root' in v else [r['body'] for r in v['rules'][:1]]
  live=set()
  def walk(s):
   if s in live:return
   live.add(s);n=S[s];t=n[0]
   if t=='call':todo.append(n[1]);kids=n[2]
   elif t in ('tuple','prim'):kids=n[-1]
   elif t=='case':kids=[n[3]]
   elif t=='let':kids=n[1:]
   elif t=='case_of':kids=[n[1]]+[x[1] for x in n[3]]+([n[4]] if n[4] else [])
   elif t in ('length','get'):kids=n[1:]
   else:kids=[]
   for k in kids:walk(k)
  for s in todo2:walk(s)
  for s in live:
   n=S[s]
   for k in n[2] if n[0]=='prim' else n[1:] if n[0] in ('get','length') else []:
    while S[k][0]=='let':k=S[k][2]
    if S[k][0]=='case_of':return True
 return False
def model(doc):
 if reject(doc):return dict(end='B14',result=None,events=[],paid=[0,0],available=None,rows={},reaches={},open={})
 D=doc['program']['definitions'];pool=doc['pool'];balances=[doc['grant']['W'],doc['grant']['C']];start=balances[:];events=[];ords=Counter();rows=Counter();reach=Counter();active=Counter();peak=Counter();cache={}
 def val(k):
  if k in cache:return cache[k]
  n=pool[k]
  v=n if type(n)==int else ('t',*[val(x) for x in n[1]]) if n[0]=='tuple' else ('c',n[1],n[3],val(n[4]))
  cache[k]=v;return v
 def pay(d,s,row,w,c,S=None):
  if len(events)>=250:raise RuntimeError('CAPPED')
  site=d+'.'+s;ords[site]+=1
  W,C=balances
  a='work' if W<w else 'construction' if C<c else 'paid'
  ev={'site':site,'quote_ordinal':ords[site],'row':row,'before':[W,C],'outcome':a,'request':[w,c],'deficit':[max(0,w-W),max(0,c-C)]}
  if a=='work' and S is not None:
   ev['request']=[w,None];ev['deficit']=[w-W,sorted({max(0,x-C) for x in S})]
  if a=='paid':balances[0]-=w;balances[1]-=c;rows[row]+=1
  ev['after']=balances[:];events.append(ev)
  if a!='paid':raise Halt(a,site)
 def run(d,args):
  v=D[d]
  if 'root' in v:env={d+'.'+k:x for k,x in zip(v['parameters'],args)};return ev(d,v['root'],env)
  # All generated rule calls have one all-variable head.
  r=v['rules'][0];env={d+'.r0.'+p[1]:x for p,x in zip(r['patterns'],args)};return ev(d,r['body'],env)
 def ev(d,s,env):
  site=d+'.'+s;reach[site]+=1;active[site]+=1;peak[site]=max(peak[site],active[site])
  try:
   n=D[d]['sites'][s];t=n[0]
   if t=='literal':pay(d,s,'literal.read',1,0);return val(n[1])
   if t=='local':pay(d,s,'local.read',1,0);return env[n[1]]
   if t=='let':v=ev(d,n[1],env);return ev(d,n[2],dict(env,**{site:v}))
   if t=='call':
    xs=[ev(d,k,env) for k in n[2]];pay(d,s,'call.ordinary',1,0);return run(n[1],xs)
   if t=='tuple':
    xs=[ev(d,k,env) for k in n[1]];j=len(xs);pay(d,s,'tuple.form',sum(map(h,xs))+j+1,j+1);return ('t',*xs)
   if t=='case':
    v=ev(d,n[3],env);pay(d,s,'case.form',h(v)+2,2);return ('c',n[1],n[2],v)
   if t=='case_of':
    v=ev(d,n[1],env)
    if type(v)!=tuple or v[0]!='c' or v[1]!=n[2]:return NONE
    for i,(j,k) in enumerate(n[3]):
     if j==v[2]:return ev(d,k,dict(env,**{site+'.b'+str(i):v[3]}))
    return ev(d,n[4],env)
   if t=='length':
    v=ev(d,n[1],env)
    if type(v)==tuple and v[0]=='t':
     j=len(v)-1;pay(d,s,'length.tuple',1+bits(j),bits(j));return j
    pay(d,s,'length.wrong-kind',h(v)+1,0);return NONE
   if t=='get':
    x=ev(d,n[1],env);y=ev(d,n[2],env);ok=type(x)==tuple and x[0]=='t' and type(y)==int;inside=ok and y<len(x)-1
    row='get.inside' if inside else 'get.outside' if ok else 'get.wrong-kind'
    pay(d,s,row,h(x)+h(y)+1,0);return x[y+1] if inside else NONE
   assert t=='prim';f=n[1];x,y=[ev(d,k,env) for k in n[2]]
   if type(x)!=int or type(y)!=int:pay(d,s,f+'.wrong-kind',h(x)+h(y)+1,0);return NONE
   a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
   if f=='add':
    v=x+y;S=[a+1] if a==b and a>=2 else [m,m+1];pay(d,s,'add.natural',a+b+3*(m+1)+4*p,bits(v),S);return v
   if f=='sub':
    v=max(0,x-y)
    S=[1] if a<b else list(range(1,max(1,a-1)+1)) if a==b else list(range(1,a+1)) if a==b+1 else [a-1,a]
    pay(d,s,'sub.natural',a+b+a+4*p+2*(m+1),bits(v),S);return v
   pay(d,s,'compare.same-width' if a==b else 'compare.different-width',a+b+4+4*p+(2*m if a==b else 0),2);return ('c','order',0 if x<y else 1 if x==y else 2,EMPTY)
  finally:active[site]-=1
 try:
  pay('main','entry','top.entry',1,0);r=run('main',[val(doc['admissions'][doc['offered'][0]])]);end='return'
 except Halt as ex:r=None;end=ex.why
 return dict(end=end,result=r,events=events,paid=[start[i]-balances[i] for i in range(2)],available=balances,rows=dict(rows),reaches=dict(reach),open=dict(peak))
