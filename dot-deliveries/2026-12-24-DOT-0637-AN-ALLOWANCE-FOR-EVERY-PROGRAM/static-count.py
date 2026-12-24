"""Static tree counting only, not evaluator. Counts each written paid site once per invocation; branch-sum envelope."""
from pathlib import Path
import json,collections,sys
D=Path(__file__).parent
C=collections.Counter
def local(ds,f):
 a=C();calls=C()
 for st in ds[f]['sites'].values():
  t=st[0]
  if t in ('local','literal','call'):a['unit']+=1
  elif t=='prim':a[st[1]]+=1
  elif t=='tuple':a['tuple'+str(len(st[1]))]+=1
  elif t in ('get','length','case'):a[t]+=1
  elif t not in ('let','case_of'):raise ValueError(t)
  if t=='call' and st[1]!=f:calls[st[1]]+=1
 return a,calls
def add(a,b,k=1):
 for j,v in b.items():a[j]+=k*v
 return a
def graph_counts(doc,limits,skip=(),root=None):
 ds=doc['program']['definitions'];out={};active=set()
 def f(n):
  if n in out:return out[n]
  if n in active:raise ValueError('mutual recursion')
  active.add(n);v,cs=local(ds,n)
  for g,t in cs.items():
   if (n,g) not in skip:add(v,f(g),t)
  v=C({k:z*limits.get(n,1) for k,z in v.items()});active.remove(n);out[n]=v
  return v
 total=f(root or doc['program']['entry']).copy();total['unit']+=int(root is None)
 return total,out
def nine(doc,n,m,p,mode):
 limits={'edgesValid':m+1,'edgesFinite':m+1,'edgesForward':m+1,'maskLoop':n+1,'potLoop':n+1,'walk':p+1}
 return graph_counts(doc,limits,{('dispatch',g) for g in ['finite','negative','noPath']if g!=mode})
def eleven(doc,n,m,h,R,F,z):
 limits={'edgesValid':m+1,'forestRows':n+1,'forestLinks':n+1,'edgeDarts':m+1,
 'rotations':n+1,'rotationPositions':1,'faces':h+1,'facePositions':1,
 'euler':n+1,'countV':n+1,'countE':m+1,'countF':h+1}
 skip={('check','nonplan'),('rotations','rotationPositions'),('faces','facePositions'),('euler','eulerRoot')}
 total,out=graph_counts(doc,limits,skip)
 for fun,visits in [('rotationPositions',R+n),('facePositions',F+h),('eulerRoot',z)]:
  vec,_=graph_counts(doc,limits,root=fun)
  add(total,vec,visits)
 return total,out
if __name__=='__main__':
 root=Path(sys.argv[1]);docs={n:json.loads((next(root.glob(n+'-*'))/'program.json').read_text()) for n in ('09','11')}
 for mode in ('finite','noPath','negative'):
  base,a=nine(docs['09'],0,0,0,mode)
  terms={x:dict(nine(docs['09'],int(x=='n'),int(x=='m'),int(x=='p'),mode)[0]-base) for x in ('n','m','p')}
  print(mode,dict(base),terms)
  assert nine(docs['09'],3,4,5,mode)[0]==add(add(add(base.copy(),terms['n'],3),terms['m'],4),terms['p'],5)
 print('plan count coefficients')
 base,_=eleven(docs['11'],0,0,0,0,0,0)
 names=('n','m','h','R','F','z')
 vectors={x:dict(eleven(docs['11'],*[int(y==x)for y in names])[0]-base) for x in names}
 for j,x in enumerate(names[:3]):
  a=[0]*6;a[j]=a[5]=1
  v=eleven(docs['11'],*a)[0]-base-C(vectors[x])-C(vectors['z'])
  vectors['z'+x]=dict(v)
 print('plan',dict(base),vectors)
 out=base.copy()
 for x,k in zip(names,(3,4,5,8,8,2)):add(out,vectors[x],k)
 for x,k in zip(names[:3],(6,8,10)):add(out,vectors['z'+x],k)
 assert out==eleven(docs['11'],3,4,5,8,8,2)[0]
