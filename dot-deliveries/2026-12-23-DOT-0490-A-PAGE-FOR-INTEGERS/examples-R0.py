from integer import evaluate
def en(x):return ('P',x) if x>=0 else ('N',-x-1)
def de(z):return z[1] if z[0]=='P' else -z[1]-1
class Meter:
 def __init__(self):self.w=self.c=self.lines=0
 def call(self,op,*xs):
  r=evaluate(op,*map(en,xs));self.w+=r['W'];self.c+=r['C'];self.lines+=1
  if op=='compare':return r['value']
  if op=='divmod':return de(r['value'][1]),r['value'][2]
  return de(r['value'])
 def summary(self):return self.lines,self.w,self.c
def gcd(new):
 m=Meter();a,b,d=30,21,3
 assert m.call('divmod',a,d)[1]==m.call('divmod',b,d)[1]==0
 if new: ans=m.call('add',m.call('mul',a,-2),m.call('mul',b,3));truth=m.call('compare',ans,d)==0
 else:
  # natural difference encoding, a*u+b*w=d+a*v+b*z
  left=m.call('add',m.call('mul',a,0),m.call('mul',b,3))
  right=m.call('add',m.call('add',d,m.call('mul',a,2)),m.call('mul',b,0))
  truth=m.call('compare',left,right)==0
 assert truth;return m.summary()
def det(new):
 m=Meter();A=[[2,1,3],[4,2,1],[1,5,2]]
 ps=[(0,1,2),(1,2,0),(2,0,1)];ns=[(2,1,0),(1,0,2),(0,2,1)]
 def prod(p):return m.call('mul',m.call('mul',A[0][p[0]],A[1][p[1]]),A[2][p[2]])
 def totals(ps):
  v=[prod(p) for p in ps];return m.call('add',m.call('add',v[0],v[1]),v[2])
 a,b=totals(ps),totals(ns)
 if new:res=m.call('sub',a,b)
 else:
  # two-row magnitude baseline must branch and carry sign output
  sign=m.call('compare',a,b);res=m.call('sub',max(a,b),min(a,b))*(1 if sign>=0 else -1)
 assert res==49,(res,a,b); return m.summary()
def equation(new):
 m=Meter()
 if new:res=m.call('add',m.call('mul',-3,1),m.call('mul',5,2));truth=m.call('compare',res,7)==0
 else:truth=m.call('compare',m.call('mul',5,2),m.call('add',7,m.call('mul',3,1)))==0
 assert truth;return m.summary()
for f in (gcd,det,equation):print(f.__name__,'split',f(False),'signed',f(True))
