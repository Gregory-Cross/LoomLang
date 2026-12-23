import sys, json
import graph
sys.set_int_max_str_digits(0)
doc=graph.graph('snf')
def case(b):
 a=1<<(b-1)
 return dict(m=1,n=1,A=[[a]],B=[[a]],D=[[a]],U=[[1]],Ui=[[1]],V=[[1]],Vi=[[1]],q=[])
def cost(b):
 r,m=graph.model(doc,graph.inp(case(b)));assert r==1
 return m.W,m.C,m.E
# Frozen family A=D=B=[2^(b-1)] and identity witnesses; b≥2.
lo=2;hi=2
while cost(hi)[0]<=10_000_000:lo=hi;hi*=2
while hi-lo>1:
 mid=(hi+lo)//2
 if cost(mid)[0]<=10_000_000:lo=mid
 else:hi=mid
for b in [2,1024,lo,hi]:
 print(json.dumps(dict(bit_width=b,W=cost(b)[0],C=cost(b)[1],E=cost(b)[2],description='A=B=D=[2^(b-1)], U=Ui=V=Vi=[1]')))
