"""Exact frozen per-body tariffs for signed choice, E4-b. Pure size arithmetic, no AST execution."""
def b(n):return max(1,n.bit_length())
def plus(*p):return tuple(sum(x[j] for x in p)for j in (0,1))
def U(n):return n,0
def K(n):return b(n)+2,2
def p(a,z):return b(2*(a+z+2))
def cmp(x,y):
 a,z=b(x),b(y);return a+z+4+4*p(a,z)+2*max(a,z)*(a==z),2
def add(x,y):
 a,z=b(x),b(y);return a+z+3*(max(a,z)+1)+4*p(a,z),b(x+y)
def sub(x,y):
 a,z=b(x),b(y);return 2*a+z+2*(max(a,z)+1)+4*p(a,z),b(max(0,x-y))
def mul(x,y):
 a,z=b(x),b(y);return a*z+5*(a+z)+8*p(a,z),b(x*y)
def div(x,y):
 assert y>0
 a,z=b(x),b(y);q,r=divmod(x,y)
 if z>a:return 3*a+z+8+8*p(a,z),a+4
 return 3*a+4*z+10+(a-z+1)*(z+3)+8*p(a,z),3+b(q)+b(r)
def fromcost(n):return plus(U(1),K(n))
def negcost(n):return plus(U(3),cmp(n,0),K(n))
def flipcost(x):return plus(U(3),(negcost(x)if x>=0 else fromcost(-x)))
def diffcost(a,z):return plus(U(5),cmp(a,z),sub(max(a,z),min(a,z)),(negcost(z-a)if a<z else fromcost(a-z)))
def sumcost(x,y):
 a,z=abs(x),abs(y)
 if x>=0 and y>=0:return plus(U(5),add(a,z),fromcost(a+z))
 if x<0 and y<0:return plus(U(5),add(a,z),negcost(a+z))
 return plus(U(5),diffcost(a,z)if x>=0 else diffcost(z,a))
def productcost(x,y):
 a,z=abs(x),abs(y)
 return plus(U(5),mul(a,z),(fromcost(a*z)if (x>=0)==(y>=0)else negcost(a*z)))
def comparecost(x,y):
 if (x>=0)!=(y>=0):return U(3)
 return plus(U(4),cmp(abs(x),abs(y))if x>=0 else cmp(abs(y),abs(x)))
def tuplecost(r):return b(r)+4,3
def dividecost(x,d):
 q,r=divmod(abs(x),d)
 if x>=0:return plus(U(16),div(x,d),fromcost(q),tuplecost(r))
 if r==0:return plus(U(18),div(-x,d),cmp(r,0),negcost(q),tuplecost(0))
 return plus(U(20),div(-x,d),cmp(r,0),add(q,1),sub(d,r),negcost(q+1),tuplecost(d-r))
def body(op,x,y=0):
 if op=='fromNat':return fromcost(x)
 if op=='negative':return negcost(x)
 if op=='negate':return flipcost(x)
 if op=='abs':return U(2)
 if op=='difference':return diffcost(x,y)
 if op=='add':return sumcost(x,y)
 if op=='subtract':return plus(U(4),flipcost(y),sumcost(x,-y))
 if op=='multiply':return productcost(x,y)
 if op=='compare':return comparecost(x,y)
 if op=='dividePositive':return dividecost(x,y)
 raise ValueError(op)
