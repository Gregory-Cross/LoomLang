"""Exact natural-payload definitions, no signed arithmetic in candidate operations."""
def P(a): return (0,a)
def N(a): return (1,a)
def absval(x): return x[1]+x[0]
def frompair(a,b): return P(a-b) if a>=b else N(b-a-1)
def signed(s,m): return P(m) if not s or m==0 else N(m-1)
def neg(x): return signed(1-x[0],absval(x))
def compare(x,y):
    s,a=x;t,b=y
    if s!=t:return 1 if s==0 else -1
    return ((a>b)-(a<b))*(1-2*s)
def add(x,y):
    s,a=x;t,b=y
    if not s and not t:return P(a+b)
    if s and t:return N(a+b+1)
    return frompair(a,b+1) if not s else frompair(b,a+1)
def sub(x,y): return add(x,neg(y))
def mul(x,y):return signed(x[0]!=y[0],absval(x)*absval(y))
def qr(x,y):
    A,B=absval(x),absval(y)
    if B==0:return (P(0),x)
    u,v=divmod(A,B)
    if x[0] and v:u,v=u+1,B-v
    return signed(x[0]!=y[0],u),P(v)
def gcd_factors(x,y):
    A,B=absval(x),absval(y);a,b=A,B
    while b:a,b=b,a%b
    if not a:return (P(0),P(0),P(0))
    return P(a),signed(x[0],A//a),signed(y[0],B//a)
