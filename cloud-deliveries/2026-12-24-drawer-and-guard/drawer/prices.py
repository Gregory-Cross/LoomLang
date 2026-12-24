"""The prices of the ten bodies by PRICE.md and the price table of edition 4, written anew, beside the evaluator: 400 random calls."""
from common import *
# prices of the ten bodies from PRICE.md and table E4-b, written anew from the Lean text, beside the evaluator
import random
from native import program,want
random.seed(613)
b=lambda n:max(1,n.bit_length()); pw=lambda a,c:b(2*(a+c+2))
h=lambda v:b(v) if type(v) is int else 1
def cmp_(x,y):
    a,c=b(x),b(y); return (a+c+3+4*pw(a,c)+1+(2*a if a==c else 0),2)
def sub(x,y): a,c=b(x),b(y); return (a+c+a+4*pw(a,c)+2*(max(a,c)+1),b(max(x-y,0)))
def mul(x,y): a,c=b(x),b(y);R=a+c; return (a+c+R+R+8*pw(a,c)+a*c+2*R,b(x*y))
def and_(x,y): a,c=b(x),b(y);R=min(a,c); return (a+c+R+4*pw(a,c)+R+1,b(x&y))
least=lambda c:0 if c==1 else 2**(c-1)
def shr(x,y):
    a,c=b(x),b(y);near=c<=b(a);R=max(1,a-least(c)) if near else 1
    return (a+c+R+4*b(2*(a+2))+(c+R if near else 1),max(1,a-y))
def shl(x,y): a,c=b(x),b(y);R=a+2**c-1; return (a+c+R+4*b(2*(R+2))+c+R,a+y)
def div(x,y):
    a,c=b(x),b(y)
    if a<c: return (a+c+a+4+8*pw(a,c)+a+4,a+4)
    B=c+1;K=a-c+1; return (a+c+a+4+B+K+8*pw(a,c)+B+K*(B+1)+c+a+4,3+b(x//y)+b(x%y))
S=lambda *p:(sum(x[0] for x in p),sum(x[1] for x in p)); R=(1,0); H=lambda z:(b(z)+2,2)
def body(k,v):
    if any(type(x) is not int for x in v): return S(R,R,(h(v[0])+h(v[-1])+1,0))
    if k=='mask': i=v[0]; return S(R,R,cmp_(i,i),R,R,R,shl(1,i),sub(1<<i,1),H((1<<i)-1))
    x,y=v; B=S(R,R,cmp_(x,y))
    if k in('eq','lt','le','min','max'): return S(B,R,H({'eq':int(x==y),'lt':int(x<y),'le':int(x<=y),'min':min(x,y),'max':max(x,y)}[k]))
    if k=='mul': return S(B,R,R,mul(x,y),H(x*y))
    if k=='bit': return S(B,R,R,R,shr(x,y),and_(x>>y,1),H(x>>y&1))
    B=S(B,R,R,cmp_(0,y))
    if y==0: return S(B,R)
    j=int(k=='remainder'); return S(B,R,R,R,div(x,y),(2+b(j),0),H(divmod(x,y)[j]))
def ingress(k,v):   # entry, get of each argument (local, literal, get), the call
    p=[(1,0),(1,0)]
    for i in range(len(v)): p+=[R,R,(2+b(i),0)]
    return S(*p)
n=bad=0; kinds={}
for k in drawer.NAMES:
    P=program(k)
    for t in range(40):
        w=random.choice((1,2,3,5,9,20,60)); num=lambda w:random.randrange(2**w)
        v=[num(random.choice((1,3,6)) if k=='mask' else w)] if k=='mask' else [num(w),num(6) if k=='bit' and t%4 else num(random.choice((w,3,1)))]
        if t%8==7: v[random.randrange(len(v))]=random.choice((('tuple',),('tuple',5,6),('case','option',2,1,3)))
        if t%8==5 and k!='mask': v[1]=0
        if t%8==6 and k!='mask': v[1]=v[0]
        s=summary(run(start(P,v))); got=(s[3],s[4]); hope=S(ingress(k,v),body(k,v)); W=want(k,*v)
        n+=1; ok=got==hope and s[2]==(W,None); bad+=not ok; key='none' if 'option.0' in W else 'some'; kinds[key]=kinds.get(key,0)+1
        if not ok and bad<6: print(k,v,s[2:5],hope,W)
print(n,'runs',bad,'differ',kinds)
