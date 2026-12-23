"""Independent price recurrences on mathematical values, not the E3 graph."""
def plus(*ps):return tuple(sum(x[i] for x in ps) for i in (0,1))
def R(k=1):return k,0
def B(x):return max(1,x.bit_length())
def widths(x,y):
    a,b=B(x),B(y);return a,b,max(a,b),B(2*(a+b+2))
def A(x,y):
    a,b,m,p=widths(x,y);return a+b+3*(m+1)+4*p,B(x+y)
def S(x,y):
    a,b,m,p=widths(x,y);return a+b+a+4*p+2*(m+1),B(max(x-y,0))
def K(x,y):
    a,b,m,p=widths(x,y);return a+b+4+4*p+(2*m if a==b else 0),2
def F(x):return B(x)+2,2
def TT(x,y):return x+y+3,3
def ret2(q,r):return TT(B(q),B(r))
def zz(x):return (x<0,-x-1 if x<0 else x)
def pn(x):return plus(R(2),K(x,0),R(),F(0)) if not x else plus(R(4),K(x,0),S(x,1),F(x-1))
def diff(x,y):
    return plus(R(5),K(x,y),S(y,x),S(y-x,1),F(y-x-1)) if x<y else plus(R(4),K(x,y),S(x,y),F(x-y))
def mixed(x,y):
    return plus(R(5),K(x,y),S(x,y),S(x-y,1),F(x-y-1)) if x>y else plus(R(4),K(x,y),S(y,x),F(y-x))
def add(a,b):
    s,x=zz(a);t,y=zz(b)
    if not s and not t:return plus(R(4),A(x,y),F(x+y))
    if s and t:return plus(R(5),A(x,y),A(x+y,1),F(x+y+1))
    return plus(R(5),mixed(y,x) if s else mixed(x,y))
def sub(a,b):
    s,x=zz(a);t,y=zz(b)
    if s==t:return plus(R(5),diff(y,x) if s else diff(x,y))
    if s:return plus(R(4),A(x,y),F(x+y))
    return plus(R(5),A(x,y),A(x+y,1),F(x+y+1))
def cmp(a,b):
    s,x=zz(a);t,y=zz(b)
    if s!=t:return plus(R(3),(3,2))
    return plus(R(4),K(y,x) if s else K(x,y))
def neg(a):
    s,x=zz(a)
    if s:return plus(R(3),A(x,1),F(x+1))
    return plus(R(),pn(x))
def size(a):
    s,x=zz(a)
    return plus(R(3),A(x,1)) if s else R(2)
def ladder(n,d,w):
    chk=plus(R(2),K(d,n))
    if d>n:return plus(chk,R(2),ret2(0,n))
    # child quotient floor(n/(2d)), represented weighted value
    j,r=divmod(n,2*d);z=2*w*j
    c=plus(chk,R(13),A(d,d),A(w,w),ladder(n,2*d,2*w),K(d,r))
    if d>r:return plus(c,R())
    return plus(c,R(8),A(z,w),S(r,d),ret2(z+w,r-d))
def nmul(a,b):
    c=plus(R(2),K(a,0))
    if not a:return plus(c,R())
    c=plus(c,R(2),K(b,0))
    if not b:return plus(c,R())
    return plus(c,R(8),ladder(b,1,a))
def mulmix(x,y):
    c=plus(R(2),K(x,0))
    if not x:return plus(c,R(),F(0))
    return plus(c,R(5),A(y,1),nmul(x,y+1),S(x*(y+1),1),F(x*(y+1)-1))
def mul(a,b):
    s,x=zz(a);t,y=zz(b)
    if not s and not t:return plus(R(5),nmul(x,y),F(x*y))
    if s and t:return plus(R(7),A(x,1),A(y,1),nmul(x+1,y+1),F((x+1)*(y+1)))
    return plus(R(5),mulmix(y,x) if s else mulmix(x,y))
def divpp(q,r):return plus(R(2),F(q),F(r),TT(1,1))
def divpn(q,r):return plus(R(3),pn(q),F(r),TT(1,1))
def divnp(q,r,d):
    c=plus(R(2),K(r,0))
    return plus(c,divpn(q,0)) if not r else plus(c,R(3),F(q),S(d,r),F(d-r),TT(1,1))
def divnn(q,r,d):
    c=plus(R(2),K(r,0))
    return plus(c,divpp(q,0)) if not r else plus(c,R(4),A(q,1),F(q+1),S(d,r),F(d-r),TT(1,1))
def div(a,b):
    s,x=zz(a);t,y=zz(b)
    c=R(2)
    if not t:
        c=plus(c,R(2),K(y,0))
        if not y:return plus(c,R(2),F(0),TT(1,1))
    Q,r=divmod(abs(a),abs(b));d=abs(b)
    v=plus(R(2),A(y,1)) if t else R()
    u=plus(R(2),A(x,1)) if s else R()
    body=(divnn(Q,r,d) if t else divnp(Q,r,d)) if s else (divpn(Q,r) if t else divpp(Q,r))
    return plus(c,v,u,R(15 if s else 14),ladder(abs(a),d,1),body)
def zeq(a,b):return plus(R(4),cmp(a,b))
def posrel(a,d,q,r):
    p=d*q;return plus(R(6),nmul(d,q),A(p,r),K(a,p+r))
def negrel(a,d,q,r):
    p=d*q;return plus(R(6),nmul(d,q),A(a,r),K(p,a+r))
def checknz(a,b,q,r):
    s,x=zz(a);t,y=zz(b);qs,z=zz(q)
    c=plus(R(2),plus(R(2),A(y,1)) if t else R(),R(2),K(r,abs(b)))
    if r>=abs(b):return plus(c,R())
    c=plus(c,plus(R(2),A(x,1)) if s else R(),R())
    if not s:
        if not qs and not t:return plus(c,R(5),posrel(abs(a),abs(b),z,r))
        if qs and t:return plus(c,R(6),A(z,1),posrel(abs(a),abs(b),z+1,r))
        if not qs and t:
            c=plus(c,R(2),K(z,0))
            return plus(c,R(3),K(abs(a),r)) if not z else plus(c,R())
        return plus(c,R())
    if not qs and t:return plus(c,R(5),negrel(abs(a),abs(b),z,r))
    if qs and not t:return plus(c,R(6),A(z,1),negrel(abs(a),abs(b),z+1,r))
    return plus(c,R())
def check(a,b,q,r):
    c=plus(R(3),size(b),K(abs(b),0))
    if not b:
        c=plus(c,R(4),F(0),zeq(q,0),K(int(q==0),1))
        return plus(c,R(3),zeq(a,r)) if q==0 else plus(c,R())
    return plus(c,R(6),checknz(a,b,q,r)) if r>=0 else plus(c,R(2))
def fromnat(a):return plus(R(),F(a))
def price(op,args):
    return plus(R(4 if op in ('fromnat','neg','size') else 25 if op=='check' else 13),globals()[op](*args))
