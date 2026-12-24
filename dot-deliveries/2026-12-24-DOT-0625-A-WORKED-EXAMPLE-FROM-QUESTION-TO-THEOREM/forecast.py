from pathlib import Path
import json,sys
def h(x): return max(1,x.bit_length()) if isinstance(x,int) else 1
def plus(*ps): return [sum(p[j] for p in ps) for j in range(2)]
def binary(op,x,y):
 a,b=h(x),h(y)
 if not isinstance(x,int) or not isinstance(y,int): return 'none',[a+b+1,0]
 p=h(2*(a+b+2)); m=max(a,b)
 if op=='mul':return x*y,[a+b+4*(a+b)+8*p+a*b,h(x*y)]
 if op=='add':return x+y,[a+b+3*(m+1)+4*p,h(x+y)]
 if op=='compare':return 'order.'+str((x>y)*2+(x==y)),[a+b+4+4*p+(2*m if a==b else 0),2]
 raise ValueError(op)
def predict(doc):
 def get(k):
  v=doc['pool'][k]
  if isinstance(v,int):return v
  if v[0]=='tuple':return [get(t) for t in v[1]]
  if v[0]=='case':return 'none'
  raise ValueError(v)
 x=get(doc['admissions']['input'])
 z=len(x) if isinstance(x,list) else 'none'
 lp=[1+h(z),h(z)] if isinstance(z,int) else [h(x)+1,0]
 tag,cp=binary('compare',z,3)
 prefix=plus([3,0],lp,cp) # entry, input read in length, literal
 if not isinstance(x,list): result='none'; price=prefix
 elif len(x)!=3:result='none';price=plus(prefix,[1,0])
 else:
  n,a,b=x
  av,ap=binary('mul',a,a)
  bv,bp=binary('mul',b,b)
  rv,rp=binary('add',n,bv)
  result,comp=binary('compare',av,rv)
  price=plus(prefix,[27,0],ap,bp,rp,comp) # a twice (5+5), n (5), b twice (6+6)
 if doc['grant']['W']==0: return {'full_price':price,'answer':result,'paid':[0,0],'ending':'cut'}
 return {'full_price':price,'answer':result,'paid':price,'ending':'return'}
if __name__=='__main__':
 print(json.dumps({p.stem:predict(json.loads(p.read_text())) for p in sorted(Path(sys.argv[1]).glob('*.json'))},indent=2))
