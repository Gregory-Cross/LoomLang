"""A fixed positive-arity E3 program; generate resolved site trees, then price them."""
from collections import Counter
from dataclasses import dataclass
import json
# DSL node constructors; macro expansion only, not runtime primitives.
V=lambda x:('v',x)
L=lambda x:('l',x)
C=lambda d,*xs:('call',d,xs)
T=lambda *xs:('tuple',xs)
K=lambda j,x:('case','list',j,x)
A=lambda a,b:('prim','add',a,b)
S=lambda a,b:('prim','sub',a,b)
G=lambda a,j:('get',a,L(j))
B=lambda x,a,b:('let',x,a,b)
Q=lambda a,b,l,e,g:('caseof',('prim','compare',a,b),'order',[(0,None,l),(1,None,e),(2,None,g)])
M=lambda t,z,p,b:('caseof',t,'list',[(0,None,z),(1,p,b)])
N=L('nil')
Z=L(0); O=L(1)
U=lambda x,y:K(1,T(x,y))
def gt(a,b,y,n):return Q(a,b,n,n,y)
def eq(a,b,y,n):return Q(a,b,n,y,n)
def le(a,b,y,n):return Q(a,b,y,y,n)
def let(x,a,b):return B(x,a,b)
defs={}
def D(name,params,body):defs[name]=(params.split(),body)
D('range','m a',eq(V('m'),Z,V('a'),let('t',S(V('m'),O),C('range',V('t'),U(V('t'),V('a'))))))
D('tri','m a',eq(V('m'),Z,V('a'),let('t',S(V('m'),O),C('tri',V('t'),A(V('a'),V('t'))))))
D('rev','a b',M(V('a'),V('b'),'p',C('rev',G(V('p'),1),U(G(V('p'),0),V('b')))))
D('idx','a i',M(V('a'),Z,'p',eq(V('i'),Z,G(V('p'),0),C('idx',G(V('p'),1),S(V('i'),O)))))
D('remove','a x',M(V('a'),N,'p',let('h',G(V('p'),0),let('t',G(V('p'),1),eq(V('h'),V('x'),V('t'),U(V('h'),C('remove',V('t'),V('x'))))))))
D('insert','a x',M(V('a'),U(V('x'),N),'p',let('h',G(V('p'),0),let('t',G(V('p'),1),le(V('x'),V('h'),U(V('x'),V('a')),U(V('h'),C('insert',V('t'),V('x'))))))))
D('same','a b',M(V('a'),M(V('b'),O,'q',Z),'p',M(V('b'),Z,'q',eq(G(V('p'),0),G(V('q'),0),C('same',G(V('p'),1),G(V('q'),1)),Z))))
D('walk','p x start todo len',let('r',C('remove',V('todo'),V('x')),let('y',C('idx',V('p'),V('x')),let('j',A(V('len'),O),eq(V('y'),V('start'),T(V('r'),V('j')),C('walk',V('p'),V('y'),V('start'),V('r'),V('j')))))))
D('typekey','p todo acc',M(V('todo'),V('acc'),'q',let('x',G(V('q'),0),let('w',C('walk',V('p'),V('x'),V('x'),V('todo'),Z),C('typekey',V('p'),G(V('w'),0),C('insert',V('acc'),G(V('w'),1)))))))
D('bump','tab key',M(V('tab'),U(T(V('key'),O),N),'p',let('h',G(V('p'),0),let('t',G(V('p'),1),let('s',C('same',G(V('h'),0),V('key')),eq(V('s'),O,U(T(V('key'),A(G(V('h'),1),O)),V('t')),U(V('h'),C('bump',V('t'),V('key')))))))))
D('leaf','n inv maj pre tab',eq(V('inv'),V('maj'),let('p',C('rev',V('pre'),N),let('key',C('typekey',V('p'),C('range',V('n'),N),N),C('bump',V('tab'),V('key')))),V('tab')))
D('search','n m k prev inv maj u h pre rest tab',eq(V('m'),Z,C('leaf',V('n'),V('inv'),V('maj'),V('pre'),V('tab')),gt(V('inv'),A(V('maj'),V('h')),V('tab'),gt(V('maj'),A(V('inv'),V('u')),V('tab'),let('m1',S(V('m'),O),C('scan',V('n'),V('m1'),V('k'),V('prev'),V('inv'),V('maj'),S(V('u'),V('m1')),S(V('h'),V('k')),V('pre'),V('rest'),N,Z,V('tab')))))))
D('desc','prev x k maj',gt(V('prev'),V('x'),A(V('maj'),V('k')),V('maj')))
D('scan','n m1 k prev inv maj u h pre rest skipped j tab',M(V('rest'),V('tab'),'r',let('x',G(V('r'),0),let('tail',G(V('r'),1),let('t',C('search',V('n'),V('m1'),A(V('k'),O),V('x'),A(V('inv'),V('j')),C('desc',V('prev'),V('x'),V('k'),V('maj')),V('u'),V('h'),U(V('x'),V('pre')),C('rev',V('skipped'),V('tail')),V('tab')),C('scan',V('n'),V('m1'),V('k'),V('prev'),V('inv'),V('maj'),V('u'),V('h'),V('pre'),V('tail'),U(V('x'),V('skipped')),A(V('j'),O),V('t')))))))
D('main','n',let('s',C('tri',V('n'),Z),C('search',V('n'),V('n'),Z,Z,Z,Z,V('s'),V('s'),N,C('range',V('n'),N),N)))
def compile_defs():
    program={'entry':'main','definitions':{}}
    pool={'zero':0,'one':1,'empty':['tuple',[]],'nil':['case','list',2,0,'empty']}
    for d,(params,root) in defs.items():
        sites={}
        def emit(e,scope):
            s='s'+str(len(sites));sites[s]=None;op,*a=e
            def E(x):return emit(x,scope)
            if op=='v':node=['local',scope[a[0]]]
            elif op=='l':node=['literal',{0:'zero',1:'one','nil':'nil'}[a[0]]]
            elif op=='call':node=['call',a[0],[E(c) for c in a[1]]]
            elif op=='tuple':node=['tuple',[E(c) for c in a[0]]]
            elif op=='case':node=['case',a[0],a[1],E(a[2])]
            elif op=='prim':node=['prim',a[0],[E(a[1]),E(a[2])]]
            elif op=='get':node=['get',E(a[0]),E(a[1])]
            elif op=='let':
                x,i,b=a;node=['let',E(i),emit(b,{**scope,x:d+'.'+s})]
            elif op=='caseof':
                v,choice,arms=a
                src=E(v);branches=[]
                for i,(j,x,b) in enumerate(arms):
                    env={**scope,**({x:d+'.'+s+'.b'+str(i)} if x else {})}
                    branches.append([j,emit(b,env)])
                node=['case_of',src,choice,branches,None]
            else: raise ValueError(op)
            sites[s]=node;return s
        r=emit(root,{p:d+'.'+p for p in params})
        program['definitions'][d]={'parameters':params,'sites':sites,'root':r}
    return program,pool
@dataclass(frozen=True)
class Case:
    name:str
    j:int
    value:object
NIL=Case('list',0,())
def bits(n):return max(1,n.bit_length())
def h(x):return bits(x) if type(x)==int else 1
class Meter:
    def __init__(self,program):
        self.program=program;self.W=self.C=self.E=0;self.rows=Counter();self.totals=Counter()
        self.cap=10_000_000
    def pay(self,row,w,c):
        self.E+=1
        if self.E>self.cap:raise RuntimeError('CAP events')
        self.W+=w;self.C+=c;self.rows[row]+=1;self.totals[row,'W']+=w;self.totals[row,'C']+=c
    def call(self,d,args):
        f=self.program['definitions'][d]
        return self.eval(d,f['root'],dict(zip((d+'.'+p for p in f['parameters']),args,strict=True)))
    def eval(self,d,s,env):
        node=self.program['definitions'][d]['sites'][s];op,*a=node
        def E(c):return self.eval(d,c,env)
        if op=='local':self.pay(op,1,0);return env[a[0]]
        if op=='literal':self.pay(op,1,0);return {'zero':0,'one':1,'nil':NIL}[a[0]]
        if op=='let':
            val=E(a[0]);return self.eval(d,a[1],{**env,d+'.'+s:val})
        if op=='call':
            args=[E(c) for c in a[1]];self.pay(op,1,0);return self.call(a[0],args)
        if op=='tuple':
            v=tuple(E(c) for c in a[0]);j=len(v);self.pay(op,sum(map(h,v))+j+1,j+1);return v
        if op=='case':
            v=E(a[2]);self.pay(op,h(v)+2,2);return Case(a[0],a[1],v)
        if op=='case_of':
            v=E(a[0]);assert isinstance(v,Case) and v.name==a[1]
            for i,(j,b) in enumerate(a[2]):
                if j==v.j:return self.eval(d,b,{**env,d+'.'+s+'.b'+str(i):v.value})
            raise AssertionError('uncovered')
        if op=='get':
            t=E(a[0]);i=E(a[1]);assert type(t)==tuple and type(i)==int and i<len(t)
            self.pay(op,2+bits(i),0);return t[i]
        if op=='prim':
            x,y=(E(c) for c in a[1]);assert type(x)==type(y)==int
            w,b=bits(x),bits(y);m=max(w,b);p=bits(2*(w+b+2))
            if a[0]=='add':
                v=x+y;self.pay('add',w+b+3*(m+1)+4*p,bits(v));return v
            if a[0]=='sub':
                v=max(x-y,0);self.pay('sub',w+b+w+4*p+2*(m+1),bits(v));return v
            assert a[0]=='compare'
            self.pay('compare',w+b+4+4*p+(2*m if w==b else 0),2)
            return Case('order',0 if x<y else 2 if x>y else 1,())
        raise ValueError(op)
def unpack(v):
    o=[]
    while v!=NIL:
        assert isinstance(v,Case) and v.name=='list' and v.j==1
        x,v=v.value;o.append(x)
    return o
def main():
    program,pool=compile_defs()
    with open('PROGRAM.json','w') as f:json.dump({'program':program,'declarations':[['list',2]],'pool':pool},f,indent=2);f.write('\n')
    rows=[]
    known=json.load(open('COUNTS.json'))
    for n in range(1,6):
        m=Meter(program);m.pay('entry',1,0);res=m.call('main',[n])
        got=sorted([(unpack(k),v) for k,v in unpack(res)])
        assert len(got)==len({tuple(k) for k,v in got})
        assert got==[(k,v) for k,v in known[n-1]['counts']]
        row={'n':n,'W':m.W,'C':m.C,'paid_events':m.E,'rows':{r:[m.rows[r],m.totals[r,'W'],m.totals[r,'C']] for r in sorted(m.rows)}}
        rows.append(row)
        print(row,flush=True)
    with open('PRICES.json','w') as f:json.dump(rows,f,indent=2);f.write('\n')
if __name__=='__main__':main()
