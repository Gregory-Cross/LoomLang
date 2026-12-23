"""Tests the thirty rows of CATALOGUE.md on random instances.  python3 rules.py COUNT SEED [N] [--rows=1-10] [--plant-formula] [--plant-rewrite]
N: that many instances for each row are also run in the reference evaluator.
For each row: COUNT instances inside the condition as written: value of old and new, price difference against the row's
formula, the grant (the old totals), admission. Then instances outside it (any kind, not total)."""
from tree import *
import random, sys, json
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
# ---- the row's own formulas (letters as in the preamble), written from CATALOGUE.md
B=bits
def p4(a,b): return 4*B(2*(a+b+2))
def A(a,b,r): return (a+b+3*(max(a,b)+1)+p4(a,b),B(r))
def S(a,b,r): return (2*a+b+2*(max(a,b)+1)+p4(a,b),B(r))
def K(a,b): return (a+b+4+p4(a,b)+(2*max(a,b) if a==b else 0),2)
def T(vs): return (sum(map(h,vs))+len(vs)+1,len(vs)+1)
def LL(j): return (1+B(j),B(j))
def G(i): return (2+B(i),0)
r=(1,0)
def add(*v): return (sum(x[0] for x in v),sum(x[1] for x in v))
def mul(k,x): return (k*x[0],k*x[1])
def neg(x): return (-x[0],-x[1])
nat_=lambda *v: all(type(x) is int for x in v)
class Skip(Exception): pass
class Inst:
    def __init__(s,R,total=True):
        s.R=R; s.total=total; s.env=['x','u','w']; s.v=value(R)
        s.U=gen(R,['x'],1); s.V=gen(R,['x','u'],1); s.defs={}
        s.base=None
    def g(s,z=2,nat=False,op=False,env=None): return gen(s.R,s.env if env is None else env,z,nat,s.total,op)
    def wrap(s,a): return ('let','u',s.U,('let','w',s.V,a))
    def prog(s,a): return {'m':{'params':['x'],'root':s.wrap(a)},**HELP,**s.defs}
    def run(s,a,W=20000,C=None): return run(s.prog(a),s.v,W,C)
    def q(s,e):
        """(price, value) of e where the site stands; Skip when there is none"""
        if s.base is None: s.base=s.run(L(0))
        z=s.run(e)
        if z[0]!='result': raise Skip(z[0])
        return (z[2]-s.base[2]+1,z[3]-s.base[3]),z[1]
    def num(s,op=False,z=2):
        """an expression that gives a number (when total)"""
        for _ in range(200):
            e=s.g(z,nat=True,op=op)
            if not s.total: return e
            if nat_(s.q(e)[1]): return e
        raise Skip('no number')
    def hole(s,a):
        for _ in range(s.R.randint(0,2)):
            c=s.R.randrange(6); o=gen(s.R,s.env,1,True,True,True)
            if c==0: a=('tuple',s.R.choice([[o,a],[a,o],[a]]))
            elif c==1: a=('prim',s.R.choice(['add','sub','compare']),*s.R.choice([(o,a),(a,o)]))
            elif c==2: x=fresh(); a=('let',x,a,gen(s.R,s.env+[x],1))
            elif c==3: a=('call',s.R.choice(['inc','open']),[a])
            elif c==4: a=('case','option',1,a)
            else: x=fresh(); a=('case_of',a,s.R.choice(['option','order']),[(1,x,gen(s.R,s.env+[x],1))],gen(s.R,s.env,1))
        return a
RULES={}
def rule(n):
    def d(f): RULES[n]=f; return f
    return d
# Each function: Inst -> (old, new, formula) ; formula: () -> (dW,dC), asked only inside the condition
@rule(1)
def _(I): e=I.g(); x=fresh(); return ('let',x,e,X(x)),e,lambda:r
@rule(2)
def _(I): e=I.g(); f=I.g(); return ('let',fresh(),e,f),f,lambda:I.q(e)[0]
@rule(3)
def _(I):
    y=I.R.choice([X(I.R.choice(I.env)),L(I.R.choice(LITS))]); x=fresh(); f=gen(I.R,I.env+[x,x,x],3,False,I.total); return ('let',x,y,f),subst(f,x,y),lambda:r
@rule(4)
def _(I): I.defs['id']={'params':['a'],'root':X('a')}; e=I.g(); return ('call','id',[e]),e,lambda:mul(2,r)
@rule(5)
def _(I): c=L(I.R.choice(LITS)); I.defs['k']={'params':['a'],'root':c}; e=I.g(); return ('call','k',[e]),c,lambda:add(I.q(e)[0],r)
def body(I,ps,z=3,ok=lambda b:True):
    for _ in range(400):
        b=gen(I.R,ps+ps,z,False,True)
        if ok(b): return b
    raise Skip('no body')
@rule(6)
def _(I):
    k=I.R.randint(1,3); ps=[fresh('a') for _ in range(k)]; b=body(I,ps); I.defs['f']={'params':ps,'root':b}; es=[I.g() for _ in ps]
    n=b
    for p,e in reversed(list(zip(ps,es))): n=('let',p,e,n)
    return ('call','f',es),rename(n),lambda:r
def reads(I,b,a,v):
    """how often the run of body b reads its parameter a, whose value is v"""
    one=run({'m':{'params':['x'],'root':subst(b,a,L(v))},**HELP},0); two=run({'m':{'params':['x'],'root':subst(b,a,('let','zz',L(0),L(v)))},**HELP},0)
    return two[2]-one[2]
def direct(I,once):
    a=fresh('a'); b=body(I,[a],3,(lambda b:count(b,a)==1) if once else (lambda b:True)); I.defs['f']={'params':[a],'root':b}; e=I.g()
    return a,b,e,('call','f',[e]),subst(b,a,e)
@rule(7)   # read once on the run
def _(I):
    a,b,e,o,n=direct(I,True)
    def f():
        if reads(I,b,a,I.q(e)[1])!=1: raise Skip('not once')
        return mul(2,r)
    return o,n,f
@rule('7 as written')   # one written read
def _(I): a,b,e,o,n=direct(I,True); return o,n,lambda:mul(2,r)
@rule(8)
def _(I):
    a,b,e,o,n=direct(I,False)
    def f(): q,v=I.q(e); k=reads(I,b,a,v); return add(r,mul(k,r),neg(mul(k-1,q)))
    return o,n,f
@rule(9)
def _(I): e=I.g(); x=fresh(); return ('tuple',[e,rename(e)]),('let',x,e,('tuple',[X(x),X(x)])),lambda:add(I.q(e)[0],neg(mul(2,r)))
@rule(10)
def _(I):
    e=I.g(); k=I.R.randint(2,4); x=fresh(); m=[1]*k+[0]*I.R.randint(0,2); I.R.shuffle(m); sib=[I.g(1) for _ in m]
    return ('tuple',[rename(e) if i else s for i,s in zip(m,sib)]),('let',x,e,('tuple',[X(x) if i else s for i,s in zip(m,sib)])),lambda:add(mul(k-1,I.q(e)[0]),neg(mul(k,r)))
def w(I,e): return h(I.q(e)[1])
@rule(11)
def _(I): x=I.num(True); return ('prim','add',x,L(0)),x,lambda:add(r,A(w(I,x),1,I.q(x)[1]))
@rule(12)
def _(I): x=I.num(True); return ('prim','add',L(0),x),x,lambda:add(r,A(1,w(I,x),I.q(x)[1]))
@rule(13)
def _(I): x=I.num(True); return ('prim','sub',x,L(0)),x,lambda:add(r,S(w(I,x),1,I.q(x)[1]))
@rule(14)
def _(I): x=I.num(True); return ('prim','sub',x,rename(x)),L(0),lambda:add(mul(2,I.q(x)[0]),S(w(I,x),w(I,x),0),neg(r))
@rule(15)
def _(I): x=I.num(True); return ('prim','sub',L(0),x),L(0),lambda:add(I.q(x)[0],S(1,w(I,x),0))
@rule(16)
def _(I):
    x=I.num(True); y=I.num(True)
    def f(): (qx,a),(qy,b)=I.q(x),I.q(y); return add(mul(2,qy),A(B(a),B(b),a+b),S(B(a+b),B(b),a))
    return ('prim','sub',('prim','add',x,y),rename(y)),x,f
@rule(17)
def _(I):
    x=I.num(True); y=I.num(True)
    if I.total and I.q(x)[1]<I.q(y)[1]: x,y=y,x
    def f(): (qx,a),(qy,b)=I.q(x),I.q(y); return add(mul(2,qy),S(B(a),B(b),a-b),A(B(a-b),B(b),a))
    return ('prim','add',('prim','sub',x,y),rename(y)),x,f
@rule(18)
def _(I):
    x,y,z=[I.num(True) for _ in '123']
    def f():
        a,b,c=[I.q(e)[1] for e in(x,y,z)]; d=max(a-b,0); t=max(a-b-c,0)
        return add(S(B(a),B(b),d),S(B(d),B(c),t),neg(A(B(b),B(c),b+c)),neg(S(B(a),B(b+c),t)))
    return ('prim','sub',('prim','sub',x,y),z),('prim','sub',x,('prim','add',y,z)),f
@rule(19)
def _(I):
    x,y,z=[I.num(True) for _ in '123']
    def f():
        a,b,c=[I.q(e)[1] for e in(x,y,z)]
        return add(A(B(a),B(b),a+b),A(B(a+b),B(c),a+b+c),neg(A(B(b),B(c),b+c)),neg(A(B(a),B(b+c),a+b+c)))
    return ('prim','add',('prim','add',x,y),z),('prim','add',x,('prim','add',y,z)),f
@rule(20)
def _(I):
    x=I.num(True); y=I.num(True)
    if I.total and I.q(x)[1]>I.q(y)[1]: x,y=y,x
    def f(): (qx,a),(qy,b)=I.q(x),I.q(y); return add(qx,qy,S(B(a),B(b),0),neg(r))
    return ('prim','sub',x,y),L(0),f
@rule(21)
def _(I): x=I.num(True); return ('prim','compare',x,rename(x)),L(ORD(1)),lambda:add(mul(2,I.q(x)[0]),K(w(I,x),w(I,x)),neg(r))
@rule(22)
def _(I):
    x=I.num(True); y=I.num(True); t=0
    if I.total: a,b=I.q(x)[1],I.q(y)[1]; t=0 if a<b else 1 if a==b else 2
    return ('prim','compare',x,y),L(ORD(t)),lambda:add(I.q(x)[0],I.q(y)[0],K(w(I,x),w(I,y)),neg(r))
def three(I,x,y):
    c=lambda:('prim','compare',rename(x),rename(y)); n=fresh(); arms=[[(t,fresh(),I.g(1)) for t in range(3)] for _ in '123']
    f=lambda s:[('case_of',s(),'order',m,I.g(0)) for m in arms]
    st=I.R.getstate(); o=f(c); I.R.setstate(st); return ('tuple',o),('let',n,c(),('tuple',(I.R.setstate(st),f(lambda:X(n)))[1]))
@rule(23)   # numbers
def _(I): x=I.num(True); y=I.num(True); o,n=three(I,x,y); return o,n,lambda:add(mul(2,add(I.q(x)[0],I.q(y)[0],K(w(I,x),w(I,y)))),mul(-3,r))
@rule('23 as written')   # any kind
def _(I): x=I.g(op=True); y=I.g(op=True); o,n=three(I,x,y); return o,n,lambda:add(mul(2,add(I.q(x)[0],I.q(y)[0],K(w(I,x),w(I,y)))),mul(-3,r))
@rule(24)
def _(I):
    x,y=I.g(op=True),I.g(op=True); n=fresh(); s=('prim','compare',I.num(True),I.num(True)); st=[I.hole for _ in '12']
    def arms(c): return [(1,'b1',m1(c)),(2,'b2',m2(c))],m3(c)
    seeds=[I.R.random() for _ in '123']
    def mk(sd):
        def m(c): R=I.R; I.R=random.Random(sd); a=I.hole(c); I.R=R; return a
        return m
    m1,m2,m3=map(mk,seeds); c=('prim','compare',x,y); a,e=arms(c); a2,e2=arms(X(n))
    return ('case_of',s,'order',a,e),('let',n,c,('case_of',s,'order',a2,e2)),lambda:neg(r)
@rule(25)
def _(I): es=[I.g() for _ in range(I.R.randint(0,4))]; return ('length',('tuple',es)),L(len(es)),lambda:add(*[I.q(e)[0] for e in es],T([I.q(e)[1] for e in es]),LL(len(es)),neg(r))
@rule(26)
def _(I):
    es=[I.g() for _ in range(I.R.randint(1,4))]; i=I.R.randrange(len(es))
    return ('get',('tuple',es),L(i)),es[i],lambda:add(*[I.q(e)[0] for k,e in enumerate(es) if k!=i],T([I.q(e)[1] for e in es]),r,G(i))
@rule(27)
def _(I):
    es=[I.g() for _ in range(I.R.randint(0,3))]; i=len(es)+I.R.choice([0,0,1,2,7,300])
    return ('get',('tuple',es),L(i)),L(NONE),lambda:add(*[I.q(e)[0] for e in es],T([I.q(e)[1] for e in es]),(1+B(i)+1,0))
@rule(28)
def _(I):
    c,n=I.R.choice([('option',2),('order',3),('C',3)]); t=I.R.randrange(n); v=I.g(); x=fresh(); b=gen(I.R,I.env+[x,x],2,False,I.total)
    br=[(k,fresh(),I.g(1)) for k in range(n) if k!=t]; br.insert(I.R.randint(0,len(br)),(t,x,b))
    return ('case_of',('case',c,t,v),c,br,None),('let',x,v,b),lambda:(h(I.q(v)[1])+2,2)
def split(I,cond):
    j=I.R.randint(1,4); i=I.R.randrange(j); es=[I.g() for _ in range(j)]; ps=[fresh('a') for _ in es]
    R=I.R; env=I.env; I.env=['t9']; b=I.hole(X('H'))
    if cond: b=('case_of',I.num(True),'order',[],b) if 0 else ('case_of',('prim','compare',L(R.randrange(3)),L(1)),'order',[(1,fresh(),b)],gen(R,[],1))
    b=subst(b,'t9',L(1)); I.env=env
    I.defs['f']={'params':['t'],'root':subst(b,'H',('get',X('t'),L(i)))}; I.defs['g']={'params':ps,'root':subst(b,'H',X(ps[i]))}
    return ('call','f',[('tuple',es)]),('call','g',es),lambda:add(T([I.q(e)[1] for e in es]),r,G(i))
@rule(29)
def _(I): return split(I,False)
@rule('29 as written')   # one written access, perhaps on a branch
def _(I): return split(I,True)
def loop(I,shape,atomic):
    """loop(n,a,s): e(a) computed at turns that `shape` names. Returns old,new and data for the formulas."""
    R=I.R; n=R.randint(0,5); e=None
    for _ in range(100):
        e=gen(R,['a'],2,False,True,True)
        if count(e,'a'): break
    else: raise Skip('no e')
    arg=X(R.choice(I.env)) if atomic else I.g(1)
    if not atomic and arg[0] in('local','lit'): raise Skip('atomic')
    s0=I.g(1); stp=lambda q:('tuple',[X('s'),q]); jump=lambda f,x,s:('call',f,[('prim','sub',X('n'),L(1)),X('a')]+x+[s])
    test=lambda t:('prim','compare',X('n'),L(t)); f0=fresh()
    def body(f,x,q):
        if shape=='every turn': return ('let','k',stp(q()),('case_of',test(0),'order',[(1,f0,X('k'))],jump(f,x,X('k'))))
        if shape=='not on the last turn': return ('case_of',test(0),'order',[(1,f0,X('s'))],jump(f,x,stp(q())))
        return ('case_of',test(0),'order',[(1,f0,X('s'))],('case_of',test(2),'order',[(1,f0+'b',jump(f,x,stp(q())))],jump(f,x,X('s'))))
    I.defs['l']={'params':['n','a','s'],'root':body('l',[],lambda:rename(e))}
    I.defs['lc']={'params':['n','a','c','s'],'root':body('lc',[X('c')],lambda:X('c'))}
    if atomic: new=('call','lc',[L(n),arg,subst(e,'a',arg),s0])
    else: new=('let','a',arg,('call','lc',[L(n),X('a'),e,s0]))
    N={'every turn':n+1,'not on the last turn':n,'some turns':int(n>=2)}[shape]
    if N<1: raise Skip('n<1')
    qe=I.q(('let','a',arg,e))[0]; qe=add(qe,neg(I.q(arg)[0]))
    return ('call','l',[L(n),arg,s0]),new,N,n,qe,(0 if atomic else 1)
CORR={}
for nm,sh,at in ((30,'every turn',True),('30 usual loop','not on the last turn',True),('30 some turns','some turns',True),('30 argument not a name','every turn',False)):
    def mk(sh=sh,at=at):
        def f(I):
            o,n,N,J,q,x=loop(I,sh,at); I.corr=add(mul(N-1,q),(-N-J-x,0)); return o,n,lambda:add(mul(N-1,q),neg(mul(2*N-1,r)))
        return f
    RULES[nm]=mk()
def one(job):
    n,cnt,seed,pf,pr,nn=job; R=random.Random(f"{n}/{seed}"); c=Counter(); ex={}; N=0; tries=0
    while N<cnt and tries<cnt*60:
        tries+=1; I=Inst(R)
        try:
            o,w_,f=RULES[n](I); d=f()
        except Skip as x: c['skipped',str(x)]+=1; continue
        if pf and n==13: d=(d[0]+1,d[1]) if I.v==0 else d
        if pr and n==17: w_=o[3]
        st=R.getstate(); R.seed(R.random()); sd=R.random(); R.setstate(st)
        def holed(a): I.R=random.Random(sd); z=I.hole(a); I.R=R; return z
        o,w_=holed(o),holed(w_)
        if any(bad14(D['root']) for D in I.defs.values() if 'root' in D) or bad14(o): c['old refused (B14)']+=1; continue
        if bad14(w_): 
            c['only new refused (B14)']+=1
            if c['only new refused (B14)']<=3 and nn: assert nat(I.prog(w_),I.v)[0]=='refused' and nat(I.prog(o),I.v)[0]!='refused'; c['of these seen in the reference']+=1
            continue
        a,b=I.run(o),I.run(w_)
        if a[0]!='result': c['old: '+a[0]]+=1; continue
        N+=1; same=a[:2]==b[:2]; got=(a[2]-b[2],a[3]-b[3]) if b[0]=='result' else None
        c['value '+('same' if same else 'DIFFERENT')]+=1; c['saving '+('as the row' if got==d else 'NOT AS THE ROW')]+=1
        if hasattr(I,'corr'): c['saving as corrected' if got==I.corr else 'saving NOT as corrected']+=1
        if got: c['sign W'+'-0+'[(got[0]>0)-(got[0]<0)+1]+' C'+'-0+'[(got[1]>0)-(got[1]<0)+1]]+=1
        # grants: the old totals are the smallest grant of the old one
        g=I.run(w_,a[2],a[3]); fits=got is not None and min(got)>=0
        assert I.run(o,a[2],a[3])[0]=='result' and I.run(o,a[2]-1,a[3])[0]=='stop-work' and (a[3]==0 or I.run(o,a[2],a[3]-1)[0]=='stop-construction')
        c['grant rule '+('ok' if (g[0]=='result')==fits else 'BROKEN')]+=1
        if (not same or got!=d) and len(ex)<1: ex[n]=[repr(I.wrap(o))[:700],repr(I.wrap(w_))[:700],repr(I.defs)[:700],show(I.v)[:80],a[:4],b[:4],d,got]
        if N<=nn:
            for t,z in ((o,a),(w_,b)):
                y=nat(I.prog(t),I.v); ok=y[0]==z[0] and y[2:4]==z[2:4] and (z[0]!='result' or y[1]==show(z[1])); c['reference '+('agrees' if ok else 'DIFFERS')]+=1
            y=nat(I.prog(w_),I.v,a[2],a[3]); c['reference, grant '+('agrees' if (y[0]=='result')==fits else 'DIFFERS')]+=1
    # outside: nothing filtered, not total
    out=Counter()
    for _ in range(cnt//2):
        I=Inst(R,False)
        try: o,w_,f=RULES[n](I)
        except Skip: continue
        if bad14(o) or bad14(w_) or any(bad14(D['root']) for D in I.defs.values() if 'root' in D): continue
        a,b=I.run(o),I.run(w_); k=lambda z:{'result':'value','failure':'failure','stop-work':'capped at W=20000'}[z[0]]
        out[k(a)+(' = ' if a[0]==b[0] and (a[0]!='result' or a[1]==b[1]) else ' -> ')+k(b) if a[0]!='result' or a[:2]!=b[:2] else 'same value']+=1
    return n,dict(c),dict(out),ex,tries
if __name__=='__main__':
    want=[a[7:].split('-') for a in sys.argv if a.startswith('--rows=')]; lo,hi=map(int,want[0]) if want else (1,30)
    ar=[a for a in sys.argv[1:] if a.isdigit()]; cnt,seed=int(ar[0]),int(ar[1]); nn=int(ar[2]) if len(ar)>2 else 0
    jobs=[(n,cnt,seed,'--plant-formula' in sys.argv,'--plant-rewrite' in sys.argv,nn) for n in RULES if lo<=int(str(n).split()[0])<=hi]
    with ProcessPoolExecutor(2) as P:
        for n,c,o,ex,t in P.map(one,jobs):
            print(f"#{n}:",'; '.join(f"{k if type(k) is str else ' '.join(k)} {v}" for k,v in sorted(c.items(),key=str)))
            print('    outside:',o)
            for e in ex.values(): print('    first mismatch:',json.dumps(e,ensure_ascii=False,default=str))
