"""Independent arithmetic recurrence from REPORT's §4.1, not the graph interpreter.
Only rows and direct expression-body formulas; verify exact W,C in finite delivered ledgers.
"""
import csv,json
from pathlib import Path
D=Path(__file__).resolve().parent
def plus(*pairs):return sum(p[0] for p in pairs),sum(p[1] for p in pairs)
def R(n=1):return n,0
def bt(x):return max(1,x.bit_length())
def width(x,y):a,b=bt(x),bt(y);return a,b,max(a,b),bt(2*(a+b+2))
def A(x,y):
    a,b,m,p=width(x,y);return a+b+3*(m+1)+4*p,bt(x+y)
def S(x,y):
    a,b,m,p=width(x,y);return a+b+a+4*p+2*(m+1),bt(max(x-y,0))
def K(x,y):
    a,b,m,p=width(x,y);return a+b+4+4*p+(2*m if a==b else 0),2
def F(m):return bt(m)+2,2
def TT(hs):return sum(hs)+len(hs)+1,len(hs)+1
def cmpC(x,y):return plus(R(2),K(x,y))
def addC(x,y):return plus(R(2),A(x,y))
def subC(x,y):return plus(R(2),S(x,y))
def pack(s,m):
    return plus(cmpC(m,0),R(),F(m),cmpC(s,0) if m else R(0))
def neg(x):
    m=abs(x);return plus(R(4),pack(1,m)) if x>=0 else plus(R(2),F(m))
def absC(x):return R(2)[0]+F(abs(x))[0],F(abs(x))[1]
def sgnprod(a,b):return plus(cmpC(a,b),R())
def sum_parts(sa,a,sb,b):
    c=cmpC(sa,sb)
    if sa==sb:return plus(c,R(6),addC(a,b),pack(sa,a+b))
    c=plus(c,cmpC(a,b))
    if a==b:return plus(c,R(),F(0))
    if a<b:return plus(c,R(2),subC(b,a),pack(sb,b-a))
    return plus(c,R(2),subC(a,b),pack(sa,a-b))
def zadd(x,y):return plus(R(17),sum_parts(x<0,abs(x),y<0,abs(y)))
def zsub(x,y):return plus(R(4),neg(y),zadd(x,-y))
def natmul(a,b,acc):
    if not b:return plus(cmpC(0,0),R())
    return plus(cmpC(b,0),R(2),subC(b,1),addC(acc,a),natmul(a,b-1,acc+a))
def zmul(x,y):
    a,b=abs(x),abs(y);s=(x<0)^(y<0)
    return plus(R(20),sgnprod(x<0,y<0),natmul(a,b,0),pack(s,a*b))
def cmpparts(sa,a,sb,b):
    c=cmpC(sa,sb)
    if sa!=sb:return plus(c,R(),(3,2))
    return plus(c,cmpC(sa,0),cmpC(b,a) if sa else cmpC(a,b))
def zcmp(x,y):return plus(R(17),cmpparts(x<0,abs(x),y<0,abs(y)))
def natdiv(n,d,q):
    c=cmpC(n,d)
    if n<d:return plus(c,R(2),TT([bt(q),bt(n)]))
    if n==d:return plus(c,addC(q,1),R(),TT([bt(q+1),1]))
    return plus(c,subC(n,d),R(2),addC(q,1),natdiv(n-d,d,q+1))
def fixdiv(sa,sq,d,q,r):
    c=cmpC(sa,0)
    if sa:c=plus(c,cmpC(r,0))
    if sa and r:
        return plus(c,R(2),addC(q,1),pack(sq,q+1),subC(d,r),F(d-r),TT([1,1]))
    return plus(c,R(3),pack(sq,q),R(),F(r),TT([1,1]))
def zdiv(x,y):
    d=abs(y);c=plus(R(4),cmpC(d,0))
    if not d:return plus(c,R(),F(0),R(),TT([1,1]))
    q,r=divmod(abs(x),d);sa,sb=x<0,y<0
    # zdiv_nz: natdiv argument expression (mag-call four work; two reads; call),
    # fix_div: sgn call four, sgnprod's two sgn calls + call, d read, get twice, call
    return plus(c,R(4+7+4+9+1+10+1),natdiv(abs(x),d,0),
                sgnprod(sa,sb),fixdiv(sa,sa^sb,d,q,r))
func={'zadd':zadd,'zsub':zsub,'zmul':zmul,'zcmp':zcmp,'neg':neg,'abs':absC,'zdiv':zdiv}
n=0
for p in sorted(D.glob('RUNS-*.csv')):
    for r in csv.DictReader(p.open(newline='')):
        f=r['operation'];x=int(r['x']);y=int(r['y']) if r['y'] else None
        body=func[f](x) if y is None else func[f](x,y)
        overhead=R(4 if y is None else 13)  # main subject, get/arg read(s), call, entry
        seen=plus(overhead,body);need=(int(r['W']),int(r['C']))
        assert seen==need,(f,x,y,seen,need)
        n+=1
print('Independent direct price recurrences agree on',n,'complete model runs')
