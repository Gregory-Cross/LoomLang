"""Paper tariff arithmetic only: exact primitive bills for all-one word; no evaluator."""
def bits(x):return max(1,x.bit_length())
class Meter:
 def __init__(self):self.w=self.c=0
 def op(self,op,x,y):
  a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2));T=4*p
  if op=='add':z=x+y;R=m+1;g=2*R
  elif op=='sub':z=max(0,x-y);R=a;g=2*(m+1)
  elif op in ('and','xor','or'):
   z={'and':x&y,'xor':x^y,'or':x|y}[op];R=min(a,b) if op=='and' else m;g=R+1
  elif op=='shl':
   z=x<<y;R=a+(2**b-1) if x else 1;T=4*bits(2*(R+2));g=b+R if x else 1
  elif op=='shr':
   z=x>>y;T=4*bits(2*(a+2));R=max(1,a-(2**(b-1) if b>1 else 0)) if b<=bits(a) else 1;g=b+R if b<=bits(a) else 1
  else:raise ValueError(op)
  self.w+=a+b+R+T+g;self.c+=bits(z);return z
 def pair(self):return f'{self.w}/{self.c}'
def parity_scan(n,v):
 t=Meter();a=0
 while n:
  n=t.op('sub',n,1);u=t.op('and',v,1);v=t.op('shr',v,1);a=t.op('xor',a,u)
 return t,a
def parity_fold(n,v):
 t=Meter();s=1
 while s<n:s,v=t.op('add',s,s),t.op('xor',v,t.op('shr',v,s))
 return t,t.op('and',v,1)
def pop_scan(n,v):
 t=Meter();a=0
 while v:
  u=t.op('and',v,1);v=t.op('shr',v,1);a=t.op('add',a,u)
 return t,a
def pop_fold(n,v):
 t=Meter();s=1
 while s<n:
  span=t.op('add',s,s);a=t.op('sub',t.op('shl',1,s),1)
  while span<n:span,a=t.op('add',span,span),t.op('or',a,t.op('shl',a,span))
  s,v=t.op('add',s,s),t.op('add',t.op('and',v,a),t.op('and',t.op('shr',v,s),a))
 return t,v
if __name__=='__main__':
 print('|n| parity scan | parity fold | pop scan | SWAR pop fold |')
 print('|--:|--:|--:|--:|--:|')
 for n in (4,8,16,32,64,128,256,512):
  v=(1<<n)-1;p,a=parity_scan(n,v);q,b=parity_fold(n,v);r,c=pop_scan(n,v);s,d=pop_fold(n,v)
  assert a==b==n%2 and c==d==n
  print('|'+ '|'.join(map(str,(n,p.pair(),q.pair(),r.pair(),s.pair())))+'|')
