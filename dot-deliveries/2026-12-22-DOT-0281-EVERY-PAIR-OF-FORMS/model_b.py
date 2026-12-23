"""Independent explicit continuation-machine and budgeted tape projection.
Semantic values use maps/lists, unlike recursive model A's tagged tuples.
"""
from collections import Counter
def width(x):return len(format(x,'b'))
def weight(x):return width(x) if isinstance(x,int) else 1
nil={'t':[]};none={'c':'option','i':0,'v':nil}
def norm(v):
 if isinstance(v,int) or v is None:return v
 if 't' in v:return ('t',*(norm(x) for x in v['t']))
 return ('c',v['c'],v['i'],norm(v['v']))
def static(doc):
 # All entry and generated callees have a plain tree or a single var-head;
 # whole definition site sets are live under this deliberately finite syntax.
 ds=doc['program']['definitions'];live={'main'};changed=True
 while changed:
  new=live|{n[1] for d in live for n in ds[d]['sites'].values() if n[0]=='call'}
  changed=new!=live;live=new
 for d in live:
  ss=ds[d]['sites']
  for n in ss.values():
   parts=n[2] if n[0]=='prim' else n[1:] if n[0] in {'get','length'} else ()
   for k in parts:
    x=ss[k]
    while x[0]=='let':x=ss[x[-1]]
    if x[0]=='case_of':return True
 return False
def model(doc):
 if static(doc):return dict(end='B14',result=None,events=[],paid=[0,0],available=None,rows={},reaches={},open={})
 ds=doc['program']['definitions'];pool=doc['pool'];K=[doc['grant']['W'],doc['grant']['C']];initial=K[:]
 # All finite pool children precede parent labels, but resolve via fixed point
 # rather than depending on the writer's order.
 vals={};pending=dict(pool)
 while pending:
  before=len(pending)
  for k,v in tuple(pending.items()):
   if isinstance(v,int):x=v
   elif v[0]=='tuple' and all(a in vals for a in v[1]):x={'t':[vals[a] for a in v[1]]}
   elif v[0]=='case' and v[4] in vals:x={'c':v[1],'i':v[3],'v':vals[v[4]]}
   else:continue
   vals[k]=x;del pending[k]
  assert len(pending)<before
 tasks=[];results=[];events=[];counts=Counter();visits=Counter();entered=Counter();open_=Counter();peak=Counter();end='return'
 def quote(d,s,row,w,c,possible=None):
  nonlocal end
  assert len(events)<250
  key=d+'.'+s;visits[key]+=1
  W,C=K;kind='work' if W<w else 'construction' if C<c else 'paid'
  request=[w,c];deficit=[max(w-W,0),max(c-C,0)]
  if kind=='work' and possible is not None:
   request[1]=None;deficit[1]=sorted(set(max(k-C,0) for k in possible))
  old=K[:]
  if kind=='paid':
   K[0]-=w;K[1]-=c;counts[row]+=1
  events.append(dict(site=key,quote_ordinal=visits[key],row=row,before=old,outcome=kind,request=request,deficit=deficit,after=K[:]))
  if kind!='paid':end=kind
 def enter(d,args):
  v=ds[d]
  if 'root' in v:
   bindings=dict(zip([d+'.'+x for x in v['parameters']],args));s=v['root']
  else:
   r=v['rules'][0];bindings=dict(zip([d+'.r0.'+x[1] for x in r['patterns']],args));s=r['body']
  tasks.append(('eval',d,s,bindings))
 quote('main','entry','top.entry',1,0)
 if end=='return':enter('main',[vals[doc['admissions'][doc['offered'][0]]]])
 while tasks and end=='return':
  task=tasks.pop();tag,*a=task
  if tag=='close':
   open_[a[0]]-=1;continue
  if tag=='eval':
   d,s,env=a;key=d+'.'+s;entered[key]+=1;open_[key]+=1;peak[key]=max(peak[key],open_[key]);tasks.append(('close',key))
   n=ds[d]['sites'][s];t=n[0]
   if t in ('literal','local'):
    quote(d,s,t+'.read',1,0);results.append(vals[n[1]] if t=='literal' else env[n[1]]);continue
   children=n[2] if t in ('call','prim') else n[1] if t=='tuple' else [n[3]] if t=='case' else n[1:] if t in ('get','length') else [n[1]]
   tasks.append(('finish',d,s,env,n,len(children)))
   for k in reversed(children):tasks.append(('eval',d,k,env))
   continue
  d,s,env,n,N=a;t=n[0]
  xs=results[-N:] if N else []
  if N:del results[-N:]
  if t=='let':
   tasks.append(('eval',d,n[2],{**env,d+'.'+s:xs[0]}));continue
  if t=='case_of':
   v=xs[0]
   if not isinstance(v,dict) or v.get('c')!=n[2]:results.append(none);continue
   matches=[(i,k) for i,(j,k) in enumerate(n[3]) if j==v['i']]
   if matches:
    i,k=matches[0];tasks.append(('eval',d,k,{**env,d+'.'+s+'.b'+str(i):v['v']}))
   else:tasks.append(('eval',d,n[4],env))
   continue
  if t=='call':quote(d,s,'call.ordinary',1,0);enter(n[1],xs);continue
  if t=='tuple':out={'t':xs};req=(sum(weight(x)+1 for x in xs)+1,len(xs)+1);row='tuple.form';S=None
  elif t=='case':out={'c':n[1],'i':n[2],'v':xs[0]};req=(2+weight(xs[0]),2);row='case.form';S=None
  elif t=='length':
   x=xs[0];ok=isinstance(x,dict) and 't' in x
   out=len(x['t']) if ok else none;req=(1+width(out),width(out)) if ok else (1+weight(x),0);row='length.tuple' if ok else 'length.wrong-kind';S=None
  elif t=='get':
   x,y=xs;ok=isinstance(x,dict) and 't' in x and isinstance(y,int);inside=ok and y<len(x['t'])
   out=x['t'][y] if inside else none;req=(weight(x)+weight(y)+1,0);row='get.inside' if inside else 'get.outside' if ok else 'get.wrong-kind';S=None
  else:
   assert t=='prim';f=n[1];x,y=xs;S=None
   if not isinstance(x,int) or not isinstance(y,int):
    out=none;row=f+'.wrong-kind';req=(1+weight(x)+weight(y),0)
   else:
    a,b=width(x),width(y);M=max(a,b);T=4*width((a+b+2)*2)
    if f=='add':
     out=x+y;row='add.natural';req=(a+b+(M+1)+T+2*(M+1),width(out))
     S={M+1} if a==b>1 else {M,M+1}
    elif f=='sub':
     out=x-y if x>=y else 0;row='sub.natural';req=(2*a+b+T+2*M+2,width(out))
     S=({1} if a<b else range(1,max(a-1,1)+1) if a==b else range(1,a+1) if a==b+1 else (a,a-1))
    else:
     out={'c':'order','i':int(x>=y)+int(x>y),'v':nil};row='compare.same-width' if a==b else 'compare.different-width'
     req=(a+b+3+T+1+(a+b if a==b else 0),2)
  quote(d,s,row,*req,S);results.append(out)
 return dict(end=end,result=norm(results[0]) if end=='return' else None,events=events,paid=[u-v for u,v in zip(initial,K)],available=K,rows=dict(counts),reaches=dict(entered),open=dict(peak))
