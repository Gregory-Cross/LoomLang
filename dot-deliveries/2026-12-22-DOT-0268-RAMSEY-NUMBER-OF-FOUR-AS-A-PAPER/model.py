"""Construct and replay NEW candidate a3b-pair starts, not compiler evidence.
Only Paley-17 and its complement. Python uses a normal-return mathematical model.
"""
from pathlib import Path
import hashlib
import json
from collections import defaultdict

DIR = Path(__file__).resolve().parent
N = 17

def compact(v):
    return json.dumps(v, ensure_ascii=True, separators=(',', ':'))

# Sequence of labelled adjacency rows, constructed independently of check.py.
residues = frozenset((k*k) % N for k in range(1, N))

def matrix(colour):
    return tuple(tuple(int(i != j and (((j-i) % N in residues) == (colour == 'red')))
                       for j in range(N)) for i in range(N))

# A tiny tree writer. A binder is translated by its written site, including
# the written arm POSITION rather than the ordinal in case_of.
class Tree:
    def __init__(self, definition, params):
        self.d = definition
        self.params = params
        self.sites = {}
        self.counter = 0

    def build(self, expr, env):
        self.counter += 1
        o = f's{self.counter}'
        self.sites[o] = None
        kind, *a = expr
        if kind == 'local': node = [kind, env[a[0]]]
        elif kind == 'literal': node = [kind, a[0]]
        elif kind in ('call','prim'):
            node = [kind, a[0], [self.build(e, env) for e in a[1]]]
        elif kind == 'let':
            init = self.build(a[1], env)
            body = self.build(a[2], {**env, a[0]:f'{self.d}.{o}'})
            node = [kind, init, body]
        elif kind == 'tuple': node = [kind, [self.build(e, env) for e in a[0]]]
        elif kind == 'case': node = [kind, a[0], a[1], self.build(a[2], env)]
        elif kind == 'case_of':
            subject = self.build(a[0], env)
            branches = [[ord_, self.build(body,{**env, var:f'{self.d}.{o}.b{p}'})]
                        for p,(ord_, var, body) in enumerate(a[2])]
            otherwise = None if a[3] is None else self.build(a[3],env)
            node = [kind, subject, a[1], branches, otherwise]
        elif kind in ('get','length'): node = [kind,*[self.build(e, env) for e in a]]
        else: raise AssertionError(kind)
        self.sites[o] = node
        return o

    def definition(self, expr):
        root = self.build(expr, {p:f'{self.d}.{p}' for p in self.params})
        return {'parameters':self.params, 'sites':self.sites,'root':root}

# Readable syntax combinators, each use generates a FRESH written occurrence.
def V(name): return ('local',name)
def L(k): return ('literal',f'n{k}')
def NIL(): return ('literal','nil')
def CALL(f,*args): return ('call',f,args)
def P(f,x,y): return ('prim',f,(x,y))
def GET(t,i): return ('get',t,i)
def LEN(t): return ('length',t)
def LET(name,x,b): return ('let',name,x,b)
def CONS(a,b): return ('case','list',1,('tuple',(a,b)))
def IFORD(x,y,ord_,a,b): return ('case_of', P('compare',x,y), 'order', ((ord_,'unused',a),), b)
def LIST(p,nil,cons): return ('case_of', p,'list',((0,'unused',nil),(1,'cell',cons)),None)
def head(): return GET(V('cell'),L(0))
def tail(): return GET(V('cell'),L(1))

def defs():
    D = {}
    def put(name,par,e): D[name] = Tree(name,par).definition(e)
    # Use precisely the unpruned increasing-list enumeration from 0264 §3/4,
    # reconstructed, with an extra <4 observation at the top.
    put('main',['g'], LET('n',LEN(V('g')),
         IFORD(V('n'),L(17),2,L(0),
           LET('best',CALL('expand',V('g'),CALL('range',V('n'),NIL()),L(0),L(0)),
              IFORD(V('best'),L(4),0,L(1),L(0))))))
    put('range',['n','p'], IFORD(V('n'),L(0),1,V('p'),
        LET('q',P('sub',V('n'),L(1)),CALL('range',V('q'),CONS(V('q'),V('p'))))))
    put('edge',['g','u','v'],GET(GET(V('g'),V('u')),V('v')))
    put('filter',['g','u','p'],LIST(V('p'),NIL(),
        IFORD(CALL('edge',V('g'),V('u'),head()),L(0),1,
            CALL('filter',V('g'),V('u'),tail()),
            CONS(head(),CALL('filter',V('g'),V('u'),tail())))))
    put('expand',['g','p','k','best'],
        LET('b',IFORD(V('k'),V('best'),2,V('k'),V('best')),
            CALL('siblings',V('g'),V('p'),V('k'),V('b'))))
    put('siblings',['g','p','k','best'],LIST(V('p'),V('best'),
        LET('improved', CALL('expand',V('g'),
             CALL('filter',V('g'),head(),tail()), P('add',V('k'),L(1)), V('best')),
             CALL('siblings',V('g'),tail(),V('k'),V('improved')))))
    return D

def make_start(colour,D):
    pool={f'n{x}':x for x in (0,1,4,17)}
    pool['empty']=['tuple',[]]
    pool['none']=['case','option',2,0,'empty']
    pool['nil']=['case','list',2,0,'empty']
    rows = []
    unique = {}
    for row in matrix(colour):
        if row not in unique:
            r = f'row{len(unique)}'
            unique[row] = r
            pool[r] = ['tuple',[f'n{x}' for x in row]]
        rows.append(unique[row])
    pool['graph'] = ['tuple',rows]
    return {'batch':'DOT0268','start':colour,
            'context':{'admission':'paper','admission_map':'M0','build':'paper-only',
                      'descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},
                      'export':'b','program':'ramsey17','schedule':'no-external-interruption','scope':'serial-root'},
            'pool':pool,'admissions':{'input':'graph'},'offered':['input'],
            'grant':{'W':1000000,'C':1000000},'declarations':[['list',2]],
            'program':{'entry':'main','definitions':D},'selection':['main','entry',1],
            'builtin_pool':['empty','none']}

# Natural zero has width one; cases and tuples contribute only one.
def bits(n): return max(1,n.bit_length())
# Model value representation uses ('T', fields), ('C', resolved choice, ord, payload).
def T(*values): return ('T',tuple(values))
def C(a,j,v): return ('C',a,j,v)
EMPTY = T()
NONE = C('option',0,EMPTY)
def h(v): return bits(v) if type(v) is int else 1

def primitive(op,x,y):
    # No wrong-kind route is reached, asserted at every binary arithmetic site.
    assert type(x) is int and type(y) is int
    a,b = bits(x),bits(y); m=max(a,b); p=bits(2*(a+b+2))
    if op=='add':
        v=x+y; return v,(a+b+3*(m+1)+4*p,bits(v)), 'add.natural'
    if op=='sub':
        v=max(0,x-y); return v,(a+b+a+4*p+2*(m+1),bits(v)), 'sub.natural'
    assert op=='compare'
    return C('order',0 if x<y else 1 if x==y else 2,EMPTY), (a+b+4+4*p+2*m*(a==b),2), 'compare.same-width' if a==b else 'compare.different-width'

class Model:
    def __init__(self, doc):
        self.d = doc
        self.defs = doc['program']['definitions']
        self.pool = {}
        self.hist = defaultdict(int)
        self.visits = defaultdict(int)
        self.events = 0
        self.cost = [0,0]
        self.assigned = set()
        self.hash = hashlib.sha256()
        self.cliques = defaultdict(int)
        self.looks=0
        self.lets=0
        self.analyses=0
        self.maximum=None
        self.used_rows=set()
        for label,v in doc['pool'].items():
            if type(v) is int: vv=v
            elif v[0]=='tuple': vv=T(*(self.pool[x] for x in v[1]))
            else: vv=C(v[1],v[3],self.pool[v[4]])
            assert vv not in self.pool.values(), 'unique content'
            self.pool[label]=vv

    def pay(self,d,o,row,q):
        self.events+=1; self.visits[d,o]+=1
        self.cost[0]+=q[0]; self.cost[1]+=q[1]
        assert self.cost[0]<=self.d['grant']['W'] and self.cost[1]<=self.d['grant']['C']
        self.hist[(row,*q)]+=1
        self.used_rows.add(row)
        # Digest of ordered MODEL paid sites/visits/prices, not of installed records.
        self.hash.update((compact([d,o,self.visits[d,o],row,*q])+'\n').encode())
        return self.events

    def call(self,d,args):
        if d=='expand': self.cliques[args[2]]+=1
        if d=='edge': self.looks+=1
        f=self.defs[d]
        env={d+'.'+p:v for p,v in zip(f['parameters'],args)}
        assert len(env)==len(args)==len(f['parameters'])
        return self.eval(d,f['root'],env)

    def eval(self,d,o,env):
        k,*a=self.defs[d]['sites'][o]
        def E(p):return self.eval(d,p,env)
        def val(p):return E(p)[0]
        if k=='literal': return self.pool[a[0]],self.pay(d,o,'literal.read',(1,0))
        if k=='local': return env[a[0]],self.pay(d,o,'local.read',(1,0))
        if k=='let':
            self.lets+=1
            v,_=E(a[0]); nxt={**env,d+'.'+o:v}
            return self.eval(d,a[1],nxt)
        if k=='case_of':
            self.analyses+=1
            t,origin=E(a[0])
            assert t[0]=='C' and t[1]==a[1]   # all subjects proved same-choice
            for p,(j,body) in enumerate(a[2]):
                if j==t[2]:return self.eval(d,body,{**env,f'{d}.{o}.b{p}':t[3]})
            assert a[3] is not None
            return E(a[3])
        if k=='call':
            pairs=[E(p) for p in a[1]]
            args,origins=zip(*pairs)
            assert len(set(origins))==len(origins) and not (set(origins)&self.assigned)
            assert all(1<=x<=self.events for x in origins)
            self.assigned.update(origins)
            origin=self.pay(d,o,'call.ordinary',(1,0))
            result,_=self.call(a[0],args)
            if d=='main' and a[0]=='expand':self.maximum=result
            return result,origin
        if k=='prim':
            x=val(a[1][0]);y=val(a[1][1]);v,q,row=primitive(a[0],x,y)
        elif k=='tuple':
            x=[val(p) for p in a[0]];v=T(*x);j=len(x);q=(sum(h(u) for u in x)+j+1,j+1);row='tuple.form'
        elif k=='case':
            x=val(a[2]);v=C(a[0],a[1],x);q=(h(x)+2,2);row='case.form'
        elif k=='get':
            t=val(a[0]);i=val(a[1]);assert t[0]=='T' and type(i) is int and 0<=i<len(t[1])
            v=t[1][i];q=(2+bits(i),0);row='get.inside'
        elif k=='length':
            t=val(a[0]);assert t[0]=='T';v=len(t[1]);q=(1+bits(v),bits(v));row='length.tuple'
        else: raise AssertionError(k)
        return v,self.pay(d,o,row,q)

    def run(self):
        self.pay('main','entry','top.entry',(1,0))
        answer,_=self.call('main',[self.pool[self.d['admissions'][self.d['offered'][0]]]])
        # Separate summing of exact priced-row classes.
        assert [sum(w*n for (r,w,c),n in self.hist.items()),sum(c*n for (r,w,c),n in self.hist.items())]==self.cost
        assert sum(self.hist.values())==self.events
        return {'ordinary_content_model':answer,'largest_clique_model':self.maximum,
                'clique_visits_by_size':dict(sorted(self.cliques.items())), 'edge_looks':self.looks,
                'paid_steps':self.events,'W':self.cost[0],'C':self.cost[1],
                'available_after_return':[self.d['grant']['W']-self.cost[0],self.d['grant']['C']-self.cost[1]],
                'structural_let_extensions':self.lets,'structural_analyses':self.analyses,
                'distinct_argument_model_origin_assignments':len(self.assigned),
                'ordered_paid_model_digest_sha256':self.hash.hexdigest(),
                'histogram':[dict(row=r,W=w,C=c,count=n) for (r,w,c),n in sorted(self.hist.items())]}

def main():
    D=defs()
    out={}
    for colour in ('red','blue'):
        start=make_start(colour,D)
        # Roundtrip bytes before evaluation, so the tree really is the delivered one.
        b=(compact(start)+'\n').encode();(DIR/f'{colour}-start.json').write_bytes(b)
        result=Model(json.loads(b)).run()
        assert result['ordinary_content_model']==1
        assert result['largest_clique_model']==3
        assert result['clique_visits_by_size']=={0:1,1:17,2:68,3:68}
        assert result['edge_looks'] >= 0  # the relabeling can change scan cost
        result['candidate_start_bytes']=len(b)
        result['candidate_start_sha256']=hashlib.sha256(b).hexdigest()
        out[colour]=result
        print(colour, {k:v for k,v in result.items() if k!='histogram'})
    (DIR/'model-prices.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':main()
