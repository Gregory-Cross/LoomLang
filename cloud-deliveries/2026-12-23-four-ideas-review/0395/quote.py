"""Is a proposed built-in quote ever lower than the natural work it must cover?
need(op,x,y) = the E4-b rows, on the real digits, of the natural operations of the scheme
the pages describe (offset division), without calls, reads and guards."""
import sys,random
from harness import *
R=random.Random(11); L=lib('LIBRARY.json')
B=lambda x:max(1,x.bit_length())
P=lambda a,b:B(2*(a+b+2))
def add(x,y): a,b=B(x),B(y); return a+b+3*(max(a,b)+1)+4*P(a,b)
def sub(x,y): a,b=B(x),B(y); return 2*a+b+4*P(a,b)+2*(max(a,b)+1)
def cmp(x,y): a,b=B(x),B(y); return a+b+4+4*P(a,b)+(2*a if a==b else 0)
def mul(x,y): a,b=B(x),B(y); return 4*(a+b)+8*P(a,b)+2*a*b
def div(x,y):
    a,b=B(x),B(y)
    if y==0: return a+b+4
    if a<b: return a+b+3*(a+4)+8*P(a,b)
    return a+b+(a+4)+3*(b+1)+8*P(a,b)+2*(a-b+1)*(3*(b+1)+1)+2*b+3
ROW={'add':add,'sub':sub,'compare':cmp,'mul':mul,'divmod':div}
pay=lambda x:(0,x) if x>=0 else (1,-x-1)
def need(op,x,y):
    (s,u),(t,v)=pay(x),pay(y)
    if op=='add':
        if s==t: return add(u,v)+(add(u+v,1) if s else 0)
        p,n=(u,v) if s==0 else (v,u)
        return cmp(p,n)+(sub(p,n)+sub(p-n,1) if p>n else sub(n,p))
    if op=='mul':
        w=(add(u,1) if s else 0)+(add(v,1) if t else 0)
        if (s==0 and u==0) or (t==0 and v==0): return w   # zero seen in the header
        a,b=abs(x),abs(y); return w+mul(a,b)+(sub(a*b,1) if s!=t else 0)
    if y==0: return div(u,0)
    d=abs(y); w=(add(v,1) if t else 0)+div(u,d); k,r=divmod(u,d)
    if s==0: return w+((cmp(k,0)+(sub(k,1) if k else 0)) if t else 0)
    return w+(sub(d,1) if not t else 0)+sub(d-1,r)+(add(k,1) if t else 0)
# the sign-aware quote of builtin.py, written again from its formulas
def aw(a,b): return a+b+3*(max(a,b)+1)+4*P(a,b)
def sw(a,b): return 2*a+b+4*P(a,b)+2*(max(a,b)+1)
def kw(a,b): return a+b+4+4*P(a,b)+2*max(a,b)
def mw(a,b): return 4*(a+b)+8*P(a,b)+2*a*b
def dw(a,b): r=a+4;c=b+1;return max(a+b+3*r+8*P(a,b),a+b+r+3*c+8*P(a,b)+2*a*(3*c+1)+2*b+3)
def tight(op,x,y):
    (s,u),(t,v)=pay(x),pay(y); a,b=B(u),B(v); m=max(a,b)
    if op=='add':
        if s==t: return 6+aw(a,b)+(aw(m+1,1) if s else 0)
        return 6+kw(a,b)+max(sw(a,b),sw(b,a))+sw(m,1)
    if op=='mul': return 8+s*aw(a,1)+t*aw(b,1)+mw(a+s,b+t)+(sw(a+s+b+t,1) if s!=t else 0)
    if y==0: return 6+a+b
    D=b+t
    return 10+t*aw(b,1)+dw(a,D)+(aw(a,1) if s and t else 0)+(kw(a,1)+sw(a,1) if t and not s else 0)+(sw(D,1)+sw(D,D) if s else 0)
def tighter(op,x,y):
    """PROPOSED: the real divisor |b| has the width of its payload or one digit more, so the
    header fixes the row up to those two cases; no reserve over all narrower divisors."""
    if op!='div' or y==0: return tight(op,x,y)
    (s,u),(t,v)=pay(x),pay(y); a,b=B(u),B(v)
    row=lambda a,b:a+b+3*(a+4)+8*P(a,b) if a<b else a+b+(a+4)+3*(b+1)+8*P(a,b)+2*(a-b+1)*(3*(b+1)+1)+2*b+3
    return tight(op,x,y)-dw(a,b+t)+max(row(a,b),row(a,b+t))
def broad(op,x,y):
    (s,u),(t,v)=pay(x),pay(y); h=max(B(u),B(v))+1; p=B(4*h+4); T=10*h+16*p+16
    if op=='add': return 8+6*T
    if op=='mul': return 8+4*T+8*h+8*p+2*h*h
    if y==0: return 6+B(u)+B(v)
    return 12+6*T+2*h*h*(3*h+7)+16*h+16*p
def pairs():
    for x in range(-70,71):
        for y in range(-70,71): yield x,y
    for _ in range(60000):
        w,z=R.randint(1,140),R.randint(1,140); e=R.choice([0,1,2])
        f=lambda n:R.choice([1,-1])*max(0,[R.getrandbits(n),(1<<n)-1,1<<(n-1)][R.randrange(3)]+R.choice([-1,0,1]))
        yield f(w),f(z)
def low(q):
    o={}
    for op in('add','mul','div'):
        n=bad=0;first=None;m=10**9;g=0
        for x,y in PAIRS:
            a,b=q(op,x,y),need(op,x,y);n+=1;m=min(m,a-b);g=max(g,a/b if b else 0)
            if a<b: bad+=1;first=first or (x,y,a,b)
        o[op]=(n,bad,first,m,round(g,1))
    return o
PAIRS=list(pairs())
t=Tally()
for op in ROW:
    for x,y in[(0,0),(1,0),(0,5),(9,3),(3,9),(2**33-1,2**32),(2**64-1,2**31+5),(2**128-1,2**64+1),(2**65,2**65-1)]:
        g=run(L,'prim:'+op,(x,y))[1]; t.see((op,x,y),g-11,ROW[op](x,y),op)   # envelope 11: entry 1, twice read 1, literal 1, get 3
t.show('own price rows against the evaluator (envelope taken off)')
t=Tally();b=[]
for l in open(D+'BUILTIN-QUOTES.jsonl'):
    r=json.loads(l); t.see((r['op'],r['a'],r['b']),tight(r['op'],r['a'],r['b']),r['proposed_quote']); t.see(('lib',r['op'],r['a'],r['b']),run(L,r['op'],(Z(r['a']),Z(r['b'])))[1],r['library'])
    b.append((r['proposed_quote']<r['library'],r['op'],r['a'].bit_length(),r['proposed_quote'],r['library'],need(r['op'],r['a'],r['b'])))
t.show('BUILTIN-QUOTES.jsonl: quote written again, and library price measured')
print('quote below the library in',sum(x[0] for x in b),'of',len(b)); print(' not below:',[x[1:] for x in b if not x[0]])
print('sign-aware quote: (pairs, too low, first, smallest slack, largest quote/need)',low(tight))
print('PROPOSED two-case division quote:',low(tighter)['div'])
print('width-only quote:',low(broad))
def broad2(op,x,y):
    h=max(B(pay(x)[1]),B(pay(y)[1]))+1; return broad(op,x,y)-(2*h*h*(3*h+7)-2*h*(3*h+7) if op=='div' and y else 0)
print('PROPOSED width-only quote with 2h(3h+7):',low(broad2)['div'],'at 128 digits',broad2('div',2**128-1,2**127+1))
print('one factor h too many in Wdiv? 2h(3h+4) >= the digit part 2L(3B+1):',all(2*(h)*(3*h+4)>=2*(a-b+1)*(3*(b+1)+1) for h in range(2,140) for a in range(1,h+1) for b in range(1,a+1)))
for w in(4,64,128): x,y=(1<<w)-1,(1<<(w-1))+1; [print('digits',w,(x>0,y>0),'div need',need('div',x,y),'sign-aware',tight('div',x,y),'two-case',tighter('div',x,y),'width-only',broad('div',x,y)) for x,y in((x,y),(x,-y),(-x,y),(-x,-y))]
print('PLANT quote without the staging steps and one correction ->','CAUGHT' if low(lambda o,x,y:tight(o,x,y)-(sw(B(pay(x)[1]),1) if o=='mul' else 12))['mul'][1] else 'MISSED')
print('built-in by need plus steps against the library and the bare natural row')
for op,k in(('add',6),('mul',8),('div',10)):
    for w in(3,64,128):
        x=(1<<w)-1; y=(1<<(w-1))+1 if op!='div' else (1<<max(1,w//2))+1
        print(op,w,[(n,'library',run(L,op,(Z(p*x),Z(q*y)))[1]-11,'need+%d'%k,need(op,p*x,q*y)+k,'quote',tight(op,p*x,q*y),tighter(op,p*x,q*y),'bare',ROW['divmod' if op=='div' else op](x,y)) for n,(p,q) in zip(('++','+-','-+','--'),((1,1),(1,-1),(-1,1),(-1,-1)))])
