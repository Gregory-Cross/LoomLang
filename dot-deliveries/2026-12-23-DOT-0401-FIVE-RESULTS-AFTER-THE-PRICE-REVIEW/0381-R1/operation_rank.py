from packing import *
from panel import OPS
# One operation at a time, same input envelope, fixed width and shift literal.
def doc(n,op,rival):
 pool={'zero':0,'one':1,'shift':n//2,'power':1<<(n//2)};s={};i=0
 def P(*x):
  nonlocal i
  k='s'+str(i);i+=1;s[k]=list(x);return k
 def L():return P('local','main.v')
 def N(k):return P('literal',k)
 def G(k):return P('get',L(),N(k))
 def B(k,l,r):return P('prim',k,[l,r])
 x=lambda:G('zero');y=lambda:G('one')
 if op=='and':r=B('sub',B('add',x(),y()),B('or',x(),y())) if rival else B('and',x(),y())
 elif op=='or':r=B('sub',B('add',x(),y()),B('and',x(),y()))if rival else B('or',x(),y())
 elif op=='xor':r=B('sub',B('or',x(),y()),B('and',x(),y()))if rival else B('xor',x(),y())
 elif op=='shl':r=B('mul'if rival else'shl',x(),N('power'if rival else'shift'))
 else:r=P('get',B('divmod',x(),N('power')),N('zero'))if rival else B('shr',x(),N('shift'))
 used={x[1]for x in s.values()if x[0]=='literal'};pool={k:v for k,v in pool.items()if k in used}
 return dict(program=dict(entry='main',definitions={'main':dict(parameters=['v'],root=r,sites=s)}),pool=pool,declarations=[],builtin_pool=[])
def R(d,v,mode):
 m=Model(d);m.tariff=mode;z=m.run(v);return z,m.W,m.C,m.E
for n in (8,64,512):
 x=(1<<n)-1;y=(1<<(n-1))+sum(1<<i for i in range(0,n-1,2))
 for op in OPS:
  v=(x,y)
  for mode in ('old','reviewer','tight'):
   a=R(doc(n,op,False),v,mode);b=R(doc(n,op,True),v,mode);assert a[0]==b[0]
   print(json.dumps(dict(n=n,op=op,mode=mode,direct=a[1:],rival=b[1:],ratio=b[1]/a[1])))
 # reuse already computed OR/AND: count binary primitive quote plus equal operand reads.
 from prices_r1 import fields,bits
 a,b=bits(x|y),bits(x&y);m=max(a,b);p=bits(2*(a+b+2))
 sub=a+b+a+4*p+2*(m+1)+2
 for mode in ('old','reviewer','tight'):
  w=fields('xor',bits(x),bits(y),mode)['W']+2
  print(json.dumps(dict(n=n,op='xor-with-intermediates',mode=mode,direct=w,rival=sub,ratio=sub/w)))
