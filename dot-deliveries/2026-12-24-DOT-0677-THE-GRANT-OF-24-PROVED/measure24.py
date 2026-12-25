"""Program 24 exact E4 *price model* and syntactic allowance, not a wire reader."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import json
from math import lcm
from pathlib import Path
import sys

@dataclass(frozen=True)
class Case:
    name: str
    tag: int
    value: object = ()

NONE = Case('option', 0)
OPS = ('read', 'call', 'get', 'len', 'tuple', 'case', 'add', 'sub', 'compare', 'mul')

def bits(x):
    return max(1, x.bit_length())

def h(x):
    return bits(x) if type(x) is int else 1

def adapt(offer):
    offer = offer.get('data', offer)
    # Exact arithmetic of the named y-2 adapter, for the valid mathematical JSON domain only.
    q, e = offer['question'], offer['evidence']
    n = q['unknowns']
    claim = q['claim']
    rows, rels, scales = [], [], []
    def whole(xs):
        d = lcm(*(x.denominator for x in xs))
        return [int(x*d) for x in xs], d
    def signed(xs):
        return tuple(Case('signed', int(x < 0), abs(x)) for x in xs)
    for row, sign, rhs in q['rows']:
        a, d = whole([Fraction(x) for x in [*row, rhs]])
        t = -1 if sign in ('>=', '>') else 1
        rows.append(signed(t*x for x in a))
        rels.append(Case('relation', {'<=':0, '>=':0, '<':1, '>':1, '=':2}[sign]))
        scales.append(Fraction(t, d))
    if claim != 'no solution':
        x, d = whole([Fraction(x) for x in e['point']])
        point = (signed(x), d)
    if claim != 'solution':
        weights = [Fraction(y)*scale for y, scale in zip(e['multipliers'], scales, strict=True)]
    if claim == 'solution':
        evidence = Case('evidence', 0, point)
    elif claim == 'no solution':
        evidence = Case('evidence', 1, signed(whole(weights)[0]))
    else:
        t = -1 if claim == 'smallest' else 1
        g, d = whole([t*Fraction(v) for v in [*q['of'], q['value']]])
        scaled, _ = whole([*(t*u for u in weights), Fraction(1,d)])
        evidence = Case('evidence',2,(signed(g), scaled.pop(), signed(scaled), *point))
    return (n, tuple(rows), tuple(rels), evidence)

def width(x):
    if type(x) is int:
        return bits(x), 1
    if isinstance(x, Case):
        return width(x.value)
    sizes = [width(a) for a in x]
    return max([1]+[a for a, b in sizes]), max([len(x)]+[b for a, b in sizes])

def piece_shape(inp):
    n,A,R,e = inp
    scalar_width, arity = width(inp)
    # 'n' is a dimension, not an arithmetic factor; don't enlarge factor count because of n.
    b = max(width(a)[0] for a in (A, R, e))
    return len(A), n, e.tag, b, arity, scalar_width

def primitive(op, a, b):
    assert type(a) is int and type(b) is int
    x,y=bits(a),bits(b)
    m,p=max(x,y),bits(2*(x+y+2))
    if op=='add':
        z=a+b
        w=x+y+3*(m+1)+4*p
    elif op=='sub':
        z=max(0,a-b)
        w=x+y+x+2*(m+1)+4*p
    elif op=='mul':
        z=a*b
        w=x*y+5*(x+y)+8*p
    elif op=='compare':
        return Case('order', 0 if a < b else 1 if a == b else 2), x+y+4+4*p+(2*m if x==y else 0), 2
    else:
        raise ValueError(op)
    return z,w,bits(z)

class Program:
    def __init__(self, path):
        j=json.loads(Path(path).read_bytes())
        self.defs = j['program']['definitions']
        self.entry = j['program']['entry']
        self.pool = {}
        def load(key):
            if key not in self.pool:
                v = j['pool'][key]
                if type(v) is not int:
                    v = tuple(map(load,v[1])) if v[0]=='tuple' else Case(v[1],v[3],load(v[4]))
                self.pool[key]=v
            return self.pool[key]
        for k in j['pool']:
            load(k)
        for f,d in self.defs.items():
            assert all(s[0]!='tuple' or len(s[1])==2 for s in d['sites'].values()), f
            assert all(s[0]!='case' or d['sites'][s[-1]][0]=='tuple' for s in d['sites'].values()), f

    def vector(self, f, mode):
        # One body's cost, with charged call sites counted here and child bodies excluded.
        d=self.defs[f]
        def at(k):
            tag,*v=d['sites'][k]
            if tag=='case_of':
                arms = [z for j,z in v[2] if (f,k)!=('main','s39') or j==mode]
                if (f,k)==('start','s0'):
                    arms = [v[2][int(mode==2)][1]]
                if v[3] is not None:
                    arms.append(v[3])
                mx=Counter()
                for arm in arms:
                    mx |= at(arm)
                return at(v[0])+mx
            if tag=='let':
                return at(v[0])+at(v[1])
            if tag in ('local','literal'):
                op,child='read',[]
            elif tag=='tuple':
                op,child='tuple',v[0]
            elif tag in ('get','length'):
                op,child=('get' if tag=='get' else 'len'),v
            elif tag=='call':
                op,child='call',v[1]
            elif tag=='case':
                op,child='case',v[-1:]
            elif tag=='prim':
                op,child=v[0],v[1]
            else:
                raise ValueError(tag)
            assert op in OPS
            return Counter([op])+sum((at(c) for c in child),Counter())
        return at(d['root'])

    def allowance(self,inp):
        m,n,mode,b,arity,_=piece_shape(inp)
        j=max(m,n)+1
        H=max(3,bits(arity),2*b+bits(j))
        p=bits(4*H+4)
        def times(f):
            v=self.vector(f,mode)
            return tuple(v[op] for op in OPS)
        R=m if mode==0 else 0 if mode==1 else m+1
        D=n+1 if mode else 0
        counts={'main':1,'wide':m+1,'point':int(mode!=1),'holds':m+1 if mode!=1 else 0,
                'row':R,'along':R*(n+1),'minus':R+(D if mode==2 else 0),'fits':R,
                'refutes':int(mode!=0),'signs':m+1 if mode else 0,'start':D,'down':D*(m+1),'cancel':D}
        cap={op:sum(counts[f]*times(f)[i] for f in self.defs)+int(op=='read') for i,op in enumerate(OPS)}
        Q=((1,0),(1,0),(H+2,0),(H+1,H),(2*H+3,3),(3,2),
           (5*H+4*p+3,H),(5*H+4*p+2,H),(4*H+4*p+4,2),(b*b+10*b+8*bits(4*b+4),2*b))
        grant=[sum(cap[op]*Q[i][a] for i,op in enumerate(OPS)) for a in (0,1)]
        return dict(m=m,n=n,mode=mode,b=b,arity=arity,H=H,call_cap=counts,event_cap=cap,grant=grant)

    def measure(self, inp):
        vcount, bcount=Counter(),Counter()
        paid=[0,0]
        def tick(op,w,c):
            vcount[op]+=1
            paid[0]+=w
            paid[1]+=c
        def invoke(f,args):
            bcount[f]+=1
            d=self.defs[f]
            def at(k,env):
                tag,*v=d['sites'][k]
                rd=lambda z: at(z,env)
                if tag in ('local','literal'):
                    tick('read',1,0); return (env if tag=='local' else self.pool)[v[0]]
                if tag=='let':
                    value=rd(v[0]); return at(v[1],env|{f+'.'+k:value})
                if tag=='case_of':
                    a=rd(v[0])
                    if not isinstance(a,Case) or a.name!=v[1]:
                        return NONE
                    z=dict(v[2]).get(a.tag,v[3])
                    return NONE if z is None else at(z,env|{f+'.'+k+'.b'+str(a.tag):a.value})
                if tag=='tuple':
                    x=tuple(map(rd,v[0]))
                    tick('tuple',sum(map(h,x))+len(x)+1,len(x)+1);return x
                if tag=='case':
                    x=rd(v[-1])
                    tick('case',h(x)+2,2);return Case(v[0],v[1],x)
                if tag=='length':
                    x=rd(v[0]);assert type(x) is tuple
                    n=len(x);tick('len',bits(n)+1,bits(n));return n
                if tag=='get':
                    x,i=map(rd,v); assert type(x) is tuple and type(i) is int and 0<=i<len(x)
                    tick('get',bits(i)+2,0);return x[i]
                if tag=='prim':
                    a,b=map(rd,v[1]); z,w,c=primitive(v[0],a,b)
                    tick(v[0],w,c);return z
                if tag=='call':
                    xs=list(map(rd,v[1]));tick('call',1,0);return invoke(v[0],xs)
                raise ValueError(tag)
            return at(d['root'],{f+'.'+k:a for k,a in zip(d['parameters'],args,strict=True)})
        tick('read',1,0)
        out=invoke(self.entry,[inp])
        return dict(paid=paid,answer=[out.name,out.tag],events=dict(vcount),bodies=dict(bcount))

if __name__=='__main__':
    P=Program(sys.argv[1])
    if sys.argv[2]=='--vectors':
        print(json.dumps({m:{f:list(map(P.vector(f,m).__getitem__,OPS)) for f in P.defs} for m in range(3)},sort_keys=True))
    else:
        for filename in sys.argv[2:]:
            v=adapt(json.loads(Path(filename).read_bytes()))
            a=P.allowance(v)
            m=P.measure(v)
            assert all(cost<=bound for cost,bound in zip(m['paid'],a['grant']))
            assert all(n<=a['call_cap'][f] for f,n in m['bodies'].items())
            assert all(n<=a['event_cap'][e] for e,n in m['events'].items())
            print(json.dumps(dict(input=Path(filename).name,**a,**m),sort_keys=True),flush=True)
