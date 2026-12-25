"""Pure mathematical prefix equations for the typed Pell checker.
No evaluator, no operational boundary test, no raw records. Healthy frozen inputs only.
"""
import json,pathlib,sys
D=pathlib.Path(__file__).resolve().parent
b=lambda n:max(1,n.bit_length())
def add(*ps):return [sum(x[j]for x in ps)for j in (0,1)]
read=[1,0];case=[3,2];done=add(read,case)
def cmp(x,y):
 a,bx=b(x),b(y);p=b(2*(a+bx+2));return [a+bx+4+4*p+(2*max(a,bx)if a==bx else 0),2]
def aq(x,y):
 a,bx=b(x),b(y);p=b(2*(a+bx+2));return [a+bx+3*(max(a,bx)+1)+4*p,b(x+y)]
def sq(x,y):
 a,bx=b(x),b(y);p=b(2*(a+bx+2));return [a+bx+a+2*(max(a,bx)+1)+4*p,b(max(0,x-y))]
def mq(x,y):
 a,bx=b(x),b(y);p=b(2*(a+bx+2));return [a*bx+5*(a+bx)+8*p,b(x*y)]
def cp(x,y):return add(read,read,cmp(x,y))
def lenp(n):return [2+b(n),b(n)]
def getp(i):return [4+b(i),0]
def natp(x):return add(read,read,read,read,cmp(x,0),read,read,read,cmp(1,1))
def mulp(x,y):return add([5,0],mq(x,y))
def addp(x,y):return add([2,0],aq(x,y))
def convp(a,p1,p2):return add(mulp(a,p1),read,aq(a*p1,p2))
def mainp(d,x,y,mode,a0,L):
 z=add(lenp(6),read,cmp(6,6),read,read,read,cmp(1,1),*(getp(i)for i in range(6)),*(natp(v)for v in (d,x,y,mode,a0)),cp(mode,2))
 if mode>2:return add(z,done)
 z=add(z,cp(a0,0))
 if not a0:return add(z,done)
 z=add(z,mulp(a0,a0),read,cmp(a0*a0,d))
 if not a0*a0<d:return add(z,done)
 z=add(z,read,addp(a0,1),addp(a0,1),read,[2,0],mq(a0+1,a0+1),cmp(d,(a0+1)**2))
 if not d<(a0+1)**2:return add(z,done)
 z=add(z,lenp(L),natp(L),cp(L,0))
 return add(z,[17,0]if L else done)
def pairp(x,y,p,q,mode):
 z=cp(x,p)
 if x!=p:return add(z,done)
 z=add(z,cp(y,q))
 if y!=q:return add(z,done)
 return add(z,cp(mode,0),done)
def finishp(x,y,p,q,odd,mode):
 z=cp(mode,2)
 if mode==2:
  z=add(z,cp(odd,0))
  if odd!=0:return add(z,done)
  z=add(z,cp(x,0))
  return add(z,cp(y,0),done)if x==0 else add(z,done)
 z=add(z,cp(mode,1))
 if mode==1:
  z=add(z,cp(odd,1))
  return add(z,[6,0],pairp(x,y,p,q,mode))if odd==1 else add(z,done)
 z=add(z,cp(mode,0))
 if mode!=0:return add(z,done)
 z=add(z,cp(odd,0))
 if odd==0:return add(z,[6,0],pairp(x,y,p,q,mode))
 X=p*p+p*p+1;Y=p*q+p*q
 return add(z,[4,0],mulp(p,p),mulp(p,p),aq(p*p,p*p),read,aq(p*p+p*p,1),mulp(p,q),mulp(p,q),aq(p*q,p*q),pairp(x,y,X,Y,mode))
def loopp(d,a0,L,i,mp,dp,ap,p2,p1,q2,q1,odd,m,z,a):
 t=add(getp(i),lenp(3),read,cmp(3,3),read,read,read,cmp(1,1),*(getp(j)for j in range(3)),*(natp(v)for v in (m,z,a)),cp(m,a0))
 if m>a0:return add(t,done),False
 t=add(t,cp(z,0))
 if not z:return add(t,done),False
 t=add(t,cp(a,0))
 if not a:return add(t,done),False
 t=add(t,addp(m,mp),mulp(ap,dp),cmp(m+mp,ap*dp))
 if m+mp!=ap*dp:return add(t,done),False
 t=add(t,read,mulp(m,m),mulp(dp,z),aq(m*m,dp*z),cmp(d,m*m+dp*z))
 if d!=m*m+dp*z:return add(t,done),False
 t=add(t,mulp(a,z),addp(a0,m),cmp(a*z,a0+m))
 if a*z>a0+m:return add(t,done),False
 t=add(t,addp(a0,m),addp(a,1),read,read,[2,0],mq(a+1,z),cmp(a0+m,(a+1)*z))
 if not a0+m<(a+1)*z:return add(t,done),False
 t=add(t,convp(ap,p1,p2),convp(ap,q1,q2),[2,0],sq(1,odd),addp(i,1),read,cmp(i+1,L))
 if i+1<L:
  t=add(t,cp(z,1));return (add(t,[15,0],addp(i,1),read),True)if z>1 else (add(t,done),False)
 if i+1==L:
  t=add(t,cp(m,a0))
  if m!=a0:return add(t,done),False
  t=add(t,cp(z,1))
  if z!=1:return add(t,done),False
  t=add(t,read,addp(a0,a0),cmp(a,a0+a0))
  return (add(t,[7,0]),True)if a==a0+a0 else (add(t,done),False)
 return add(t,done),False
rows=json.load(open(D/'FROZEN-PANEL.json'));out=[]
for r in rows:
 d,x,y,mode,a0,rs=r['input'];L=len(rs);tot=add([1,0],mainp(d,x,y,mode,a0,L));mp,dp,ap=0,1,a0;p2,p1,q2,q1=0,1,1,0;odd=0
 for i,(m,z,a)in enumerate(rs):
  q,ok=loopp(d,a0,L,i,mp,dp,ap,p2,p1,q2,q1,odd,m,z,a);assert ok
  tot=add(tot,q);p2,p1=p1,ap*p1+p2;q2,q1=q1,ap*q1+q2;mp,dp,ap=m,z,a;odd=1-odd
 tot=add(tot,finishp(x,y,p1,q1,odd,mode));out.append({'d':d,'equation_paid':tot,'frozen_paid':r['model_paid'],'match':tot==r['model_paid']})
print(json.dumps(out,indent=2))
