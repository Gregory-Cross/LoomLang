"""Finite author tariff model for E3 and proposed imported bitwise/shift rows.
Use only small fixed educational inputs; not a native evaluator or solver.
"""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import csv, json, random
def beta(x):
    assert type(x) is int and x>=0
    return max(1,x.bit_length())
def p(a,b): return beta(2*(a+b+2))
def h(x): return beta(x) if type(x) is int else 1
def arith(op,x,y):
    a,b=beta(x),beta(y);m=max(a,b);t=4*p(a,b)
    if op=='add':
        z=x+y;w=a+b+3*(m+1)+t
    elif op=='sub':
        z=max(0,x-y);w=a+b+a+t+2*(m+1)
    elif op=='cmp':
        return (x>y)-(x<y),a+b+4+t+2*m*(a==b),2
    elif op in ('and','xor','or'):
        z={'and':lambda:x&y,'xor':lambda:x^y,'or':lambda:x|y}[op]()
        r=min(a,b) if op=='and' else m
        w=a+b+r+t+2*(m+1)
    elif op=='shl':
        r=a+(1<<b)-1
        z=x<<y;w=a+b+2*r+4*beta(2*(r+2))+b+1
    elif op=='shr':
        lo=0 if b==1 else 1<<(b-1)
        r=max(1,a-lo)
        z=x>>y;w=a+b+2*r+4*beta(2*(a+2))+b*(b<=beta(a))
    else: raise ValueError(op)
    return z,w,beta(z)
def low_price(x):
    a=beta(x);R=beta(a);T=4*beta(2*(a+2))
    i=next((i for i in range(a) if (x>>i)&1),a)
    return a+R+T+2*(a+1), beta(i)
def bit_price(x,i):
    a,b=beta(x),beta(i)
    return a+b+1+4*p(a,b)+b+b+2,1
class Meter:
    def __init__(self):
        self.hist=Counter(); self.events=Counter();self.w=self.c=0
        self.visits=self.looks=self.tests=self.helper_w=self.helper_c=0
        self.low_delta=[0,0];self.bit_delta=[0,0];self.analyses=self.lets=0
    def pay(self,row,w,c):
        self.hist[row,w,c]+=1;self.events[row]+=1;self.w+=w;self.c+=c
    def local(self,x): self.pay('local',1,0);return x
    def lit(self,x): self.pay('literal',1,0);return x
    def call(self,fn,*args): self.pay('call',1,0);return fn(*args)
    def op(self,op,x,y):
        z,w,c=arith(op,x,y);self.pay(op,w,c);return z
    def get(self,x,i,row='listget'):
        assert isinstance(x,tuple) and 0<=i<len(x)
        self.pay(row,2+beta(i),0);return x[i]
    def length(self,g): self.pay('length',1+beta(len(g)),beta(len(g)));return len(g)
    def cons(self,u,t):
        self.pay('tuple',h(u)+h(t)+3,3)
        self.pay('case',3,2)
        return (u,t)
    def branch(self,t): self.analyses+=1;return t
    def let(self,t): self.lets+=1;return t
    def maxf(self,k,b):
        return self.local(k) if self.branch(self.op('cmp',self.local(k),self.local(b)))>0 else self.local(b)
    def verify_cost(self):
        assert self.w==sum(n*w for (_,w,c),n in self.hist.items())
        assert self.c==sum(n*c for (_,w,c),n in self.hist.items())
        assert sum(self.events.values())==sum(self.hist.values())
class Raw(Meter):
    def main(self,g):
        self.pay('top',1,0)
        n=self.let(self.length(self.local(g)))
        if self.branch(self.op('cmp',self.local(n),self.lit(17)))>0: return self.lit(0)
        return self.call(self.expand,self.local(g),self.call(self.rangef,self.local(n),self.lit(None)),self.lit(0),self.lit(0))
    def rangef(self,n,p):
        if self.branch(self.op('cmp',self.local(n),self.lit(0)))==0:return self.local(p)
        q=self.let(self.op('sub',self.local(n),self.lit(1)))
        return self.call(self.rangef,self.local(q),self.cons(self.local(q),self.local(p)))
    def edge(self,g,u,v):
        self.looks+=1
        return self.get(self.get(self.local(g),self.local(u),'graphget'),self.local(v),'graphget')
    def filterf(self,g,u,p):
        c=self.branch(self.local(p))
        if c is None: return self.lit(None)
        e=self.call(self.edge,self.local(g),self.local(u),self.get(self.local(c),self.lit(0)))
        if self.branch(self.op('cmp',e,self.lit(0)))==0:
            return self.call(self.filterf,self.local(g),self.local(u),self.get(self.local(c),self.lit(1)))
        return self.cons(self.get(self.local(c),self.lit(0)),self.call(self.filterf,self.local(g),self.local(u),self.get(self.local(c),self.lit(1))))
    def expand(self,g,p,k,b):
        self.visits+=1
        return self.call(self.siblings,self.local(g),self.local(p),self.local(k),self.call(self.maxf,self.local(k),self.local(b)))
    def siblings(self,g,p,k,b):
        c=self.branch(self.local(p))
        if c is None:return self.local(b)
        improved=self.let(self.call(self.expand,self.local(g),self.call(self.filterf,self.local(g),self.get(self.local(c),self.lit(0)),self.get(self.local(c),self.lit(1))),self.op('add',self.local(k),self.lit(1)),self.local(b)))
        return self.call(self.siblings,self.local(g),self.get(self.local(c),self.lit(1)),self.local(k),self.local(improved))
    def verify_rows(self,n):
        Q,L=self.visits,self.looks;X=Q-1;S=X-n
        expected={'top':1,'length':1,'cmp':n+Q+L+2,'sub':n,'add':X,'tuple':X,'case':X,'listget':2*L+3*X+S,'graphget':2*L,'call':n+1+3*Q+2*X+2*L,'literal':5+2*n+5*X+3*L+S,'local':6+5*n+10*Q+12*X+10*L+S}
        assert self.events==Counter(expected),(self.events,expected)
        assert self.analyses==n+2*Q+2*X+2*L+2
        assert self.lets==1+n+X
class Masks(Meter):
    def __init__(self,arm): super().__init__();self.arm=arm
    def main(self,g):
        self.pay('top',1,0);n=self.let(self.length(self.local(g)))
        if self.branch(self.op('cmp',self.local(n),self.lit(17)))>0:return self.lit(0)
        return self.call(self.expand,self.local(g),self.op('sub',self.op('shl',self.lit(1),self.local(n)),self.lit(1)),self.lit(0),self.lit(0))
    def expand(self,g,p,k,b):
        self.visits+=1
        return self.call(self.siblings,self.local(g),self.local(p),self.local(k),self.call(self.maxf,self.local(k),self.local(b)))
    def lowest(self,p,i):
        self.tests+=1
        w0,c0=self.w,self.c
        if self.arm=='A':v=self.op('and',self.local(p),self.op('shl',self.lit(1),self.local(i)))
        elif self.arm=='B':v=self.op('and',self.local(p),self.lit(1))
        elif self.arm=='C':v=self.op('and',self.op('shr',self.local(p),self.local(i)),self.lit(1))
        else:raise ValueError(self.arm)
        nz=self.branch(self.op('cmp',v,self.lit(0)))!=0
        if self.arm=='A':
            # Replace just the A test with named hypothetical natural bit primitive:
            # 2 local reads; proposed event; literal zero; ordinary Compare.
            wn,cn=bit_price(p,i); _,wc,cc=arith('cmp',int(nz),0)
            self.bit_delta[0]+=self.w-w0-(2+wn+1+wc)
            self.bit_delta[1]+=self.c-c0-(cn+cc)
        if nz:return self.local(i)
        return self.call(self.lowest,self.op('shr',self.local(p),self.lit(1)) if self.arm=='B' else self.local(p),self.op('add',self.local(i),self.lit(1)))
    def siblings(self,g,p,k,b):
        if self.branch(self.op('cmp',self.local(p),self.lit(0)))==0:return self.local(b)
        w0,c0=self.w,self.c
        u=self.let(self.call(self.lowest,self.local(p),self.lit(0)))
        dw,dc=self.w-w0,self.c-c0
        self.helper_w+=dw;self.helper_c+=dc
        if self.arm=='A':
            w,c=low_price(p);self.low_delta[0]+=dw-(1+w);self.low_delta[1]+=dc-c
        t=self.let(self.op('xor',self.local(p),self.op('shl',self.lit(1),self.local(u))))
        self.looks+=1
        improved=self.let(self.call(self.expand,self.local(g),self.op('and',self.local(t),self.get(self.local(g),self.local(u),'graphget')),self.op('add',self.local(k),self.lit(1)),self.local(b)))
        return self.call(self.siblings,self.local(g),self.local(t),self.local(k),self.local(improved))
    def verify_rows(self):
        Q=self.visits;X=Q-1;T=self.tests;F=T-X
        # derive from the code apart from values and event meter
        expected={'top':1,'length':1,'cmp':1+2*Q+X+T,'sub':1,'add':X+F,
            'xor':X,'and':X+T,'graphget':X,
            'shl':1+X+(T if self.arm=='A' else 0),
            'shr':F if self.arm=='B' else T if self.arm=='C' else 0,
            'call':3*Q+2*X+F,
            'literal':5+Q+4*X+2*T+F+(F if self.arm=='B' else 0),
            'local':4+10*Q+15*X+2*F+(2*T if self.arm in ('A','C') else T)}
        # Algebraic count identities cross-check all rows.
        assert self.events==Counter(expected),(self.arm,self.events,expected)
        assert self.analyses==1+2*Q+X+T
        assert self.lets==1+3*X
        assert self.looks==X
        return expected
def make_graph(n,mask):
    assert 0<=n<=17
    g=[[0]*n for _ in range(n)]
    for k,(i,j) in enumerate(combinations(range(n),2)):
        if (mask>>k)&1:g[i][j]=g[j][i]=1
    return tuple(map(tuple,g))
def panel():
    for n in range(6):
        for mask in range(1<<(n*(n-1)//2)):
            yield f'G{n}-{mask}',make_graph(n,mask)
    rng=random.Random(264)
    for k in range(200):
        n=rng.randint(1,10);bits=sum((1<<i) for i in range(n*(n-1)//2) if rng.random()<.5)
        yield f'R{k}',make_graph(n,bits)
    for q in (5,13,17):
        rs={x*x%q for x in range(1,q)}
        yield f'P{q}',tuple(tuple(int((j-i)%q in rs) for j in range(q)) for i in range(q))
def oracle(g):
    n=len(g); assert n<=17
    counts=[0]*(n+1)
    for k in range(n+1):
        for s in combinations(range(n),k):
            if all(g[i][j] for i,j in combinations(s,2)):counts[k]+=1
    return max(i for i,x in enumerate(counts) if x),sum(counts)
def row_masks(g):
    return tuple(sum((1<<j) for j,v in enumerate(r) if v) for r in g)
def run():
    for v in range(1,256):
        i=next(i for i in range(8) if v&(1<<i))
        for a in 'ABC':
            m=Masks(a)
            assert m.call(m.lowest,m.local(v),m.lit(0))==i
            m.verify_cost()
    print('low-index controls 255 x 3 PASS')
    out=[];total={a:Counter() for a in ('raw','A','B','C')};hist={a:Counter() for a in total}
    # published Paley raw model comparison, no access to its unpublished AST
    old={5:(11,11,705,2002,135),13:(79,140,6197,17101,1043),17:(154,292,12415,34331,2044)}
    for name,g in panel():
        n=len(g);maximum,Q=oracle(g);r=Raw();z=r.main(g);r.verify_cost();r.verify_rows(n)
        assert z==maximum and r.visits==Q
        if name.startswith('P'):
            assert (r.visits,r.looks,sum(r.events.values()),r.w,r.c)==old[n], (n,r.visits,r.looks,sum(r.events.values()),r.w,r.c,old[n])
        row={'id':name,'n':n,'maximum':maximum,'cliques':Q,'edges':sum(map(sum,g))//2}
        for a in ('raw','A','B','C'):
            if a=='raw':m=r
            else:
                m=Masks(a);assert m.main(row_masks(g))==maximum and m.visits==Q
                m.verify_cost();m.verify_rows()
            info=dict(W=m.w,C=m.c,paid=sum(m.events.values()),looks=m.looks,tests=m.tests,helper_W=m.helper_w,helper_C=m.helper_c,low_dW=m.low_delta[0],low_dC=m.low_delta[1],bit_dW=m.bit_delta[0],bit_dC=m.bit_delta[1])
            row.update({a+'_'+k:v for k,v in info.items()})
            total[a].update(info);hist[a].update(m.hist)
        out.append(row)
    assert len(out)==1303
    with Path('PANEL.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=list(out[0]));wr.writeheader();wr.writerows(out)
    bycat={a:{r:[sum(n*w for (rr,w,c),n in hh.items() if rr==r),sum(n*c for (rr,w,c),n in hh.items() if rr==r),sum(n for (rr,w,c),n in hh.items() if rr==r)] for r in sorted(set(rr for (rr,w,c) in hh))} for a,hh in hist.items()}
    def split_sums(pred):return {a:{k:sum(r[a+'_'+k] for r in out if pred(r)) for k in ('W','C','paid','looks','tests','helper_W','helper_C','low_dW','low_dC','bit_dW','bit_dC')} for a in total}
    summary={'all':total,'exact_reconstructable':split_sums(lambda r:not r['id'].startswith('R')),'random_reconstruction':split_sums(lambda r:r['id'].startswith('R')),'sum_by_row_W_C_events':bycat,'paley':[r for r in out if r['id'].startswith('P')],'wins_vs_raw':{a:sum(r[a+'_W']<r['raw_W'] for r in out) for a in 'ABC'},'best_arm_including_ties':{a:sum(r[a+'_W']==min(r[b+'_W'] for b in 'ABC') for r in out) for a in 'ABC'}}
    Path('COUNTS.json').write_text(json.dumps(summary,indent=2)+'\n')
    Path('TARIFF-HISTOGRAM.json').write_text(json.dumps({a:[{'row':r,'w':w,'c':c,'count':v} for (r,w,c),v in sorted(hh.items())] for a,hh in hist.items()},indent=2)+'\n')
    print('panel 1303 x 4; independent all-subset oracle and paid row arithmetic PASS')
    print('Paley raw common published counts and prices all exactly agree')
    for a,v in total.items():print(a,dict(v))
    print('wins',summary['wins_vs_raw'],'best',summary['best_arm_including_ties'])
if __name__=='__main__': run()
