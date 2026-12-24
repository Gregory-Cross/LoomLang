import json
from pathlib import Path
p=Path(__file__).parent/'first'
# Small writer generating sites from expression trees, not executing the program.
def L(name):return ('local',name)
def N(n):return ('literal',n)
def P(op,a,b):return ('prim',op,a,b)
def Get(t,i):return ('get',t,i)
def Len(t):return ('length',t)
def C(d,*args):return ('call',d,args)
def If(t,branches,other):return ('case_of',t,'order',branches,other)
def Case(choice,n,a):return ('case',choice,n,a)
def Let(label,a,b):return ('let',label,a,b)
def Tup(*args):return ('tuple',args)
def A(a,b):return P('add',a,b)
def S(a,b):return P('sub',a,b)
def Q(a,b):return P('compare',a,b)
def D(a,b):return P('divmod',a,b)
def F(d,params,e):return (d,params,e)
def main_pair(fn):return F('main',['x'],C(fn,Get(L('main.x'),N(0)),Get(L('main.x'),N(1))))
tasks=[
('T01',[[7,11],[13,4]],[11,13],[
main_pair('larger'),F('larger',['a','b'],A(L('larger.a'),S(L('larger.b'),L('larger.a'))))]),
('T02',[[4,7],[0,9]],[26,18],[
main_pair('weighted'),F('weighted',['a','b'],A(P('mul',N(3),L('weighted.a')),P('mul',N(2),L('weighted.b'))))]),
('T03',[[17,5],[7,0]],[4,0],[
main_pair('ceildiv'),F('ceildiv',['a','b'],If(Q(L('ceildiv.b'),N(0)),[(1,N(0))],C('roundup',D(L('ceildiv.a'),L('ceildiv.b'))))),
F('roundup',['pair'],If(Q(Get(L('roundup.pair'),N(1)),N(0)),[(1,Get(L('roundup.pair'),N(0)))],A(Get(L('roundup.pair'),N(0)),N(1))))]),
('T04',[[90,2],[1,5]],[6,0],[
main_pair('field'),F('field',['x','k'],P('and',P('shr',L('field.x'),L('field.k')),N(7)))]),
('T05',[0,9],['option.0(empty tuple)','option.1(8)'],[
F('main',['x'],If(Q(L('main.x'),N(0)),[(1,Case('option',0,Tup()))],Case('option',1,S(L('main.x'),N(1))))) ]),
('T06',[[0,1,2,3,8,9],[]],[3,0],[
F('main',['x'],C('walk',N(0),N(0),L('main.x'),Len(L('main.x')))),
F('walk',['i','total','xs','n'],If(Q(L('walk.i'),L('walk.n')),[(0,C('walk',A(L('walk.i'),N(1)),A(L('walk.total'),P('and',Get(L('walk.xs'),L('walk.i')),N(1))),L('walk.xs'),L('walk.n')))],L('walk.total')))]),
('T07',[45,0],[4,0],[
F('main',['x'],C('count',L('main.x'),N(0))),
F('count',['n','total'],If(Q(L('count.n'),N(0)),[(1,L('count.total'))],C('count',P('shr',L('count.n'),N(1)),A(L('count.total'),P('and',L('count.n'),N(1))))) )]),
('T08',[[48,18],[0,0]],[6,0],[
main_pair('gcd'),F('gcd',['a','b'],If(Q(L('gcd.b'),N(0)),[(1,L('gcd.a'))],C('gcd',L('gcd.b'),Get(D(L('gcd.a'),L('gcd.b')),N(1)))))]),
('T09',[[1,2,3,2,1],[1,2]],[1,0],[
F('main',['x'],C('walk',N(0),S(Len(L('main.x')),N(1)),L('main.x'))),
F('walk',['i','j','xs'],If(Q(L('walk.i'),L('walk.j')),[(0,If(Q(Get(L('walk.xs'),L('walk.i')),Get(L('walk.xs'),L('walk.j'))),[(1,C('walk',A(L('walk.i'),N(1)),S(L('walk.j'),N(1)),L('walk.xs')))],N(0)))],N(1)))]),
('T10',[[17,5,3,2],[17,5,2,7]],[1,0],[
F('main',['x'],C('check',*[Get(L('main.x'),N(i)) for i in range(4)])),
F('check',['a','b','q','r'],If(Q(L('check.b'),N(0)),[(1,N(0))],
If(Q(L('check.r'),L('check.b')),[(0,If(Q(L('check.a'),A(P('mul',L('check.b'),L('check.q')),L('check.r'))),[(1,N(1))],N(0)))],N(0))))]),
]
def compile_defs(programs,pool):
    out={}
    def put(v):
        n='n'+str(v)
        if n not in pool:pool[n]=v
        return n
    for d,params,exp in programs:
        sites={}
        def go(e):
            nm='s'+str(len(sites))
            sites[nm]=None
            form,*r=e
            if form=='literal':a=[form,put(r[0])]
            elif form=='local':a=[form,r[0]]
            elif form=='prim':a=[form,r[0],[go(r[1]),go(r[2])]]
            elif form=='get':a=[form,go(r[0]),go(r[1])]
            elif form=='length':a=[form,go(r[0])]
            elif form=='call':a=[form,r[0],[go(x) for x in r[1]]]
            elif form=='case_of':a=[form,go(r[0]),r[1],[[k,go(x)] for k,x in r[2]],go(r[3])]
            elif form=='case':a=[form,r[0],r[1],go(r[2])]
            elif form=='tuple':a=[form,[go(x) for x in r[0]]]
            else:raise ValueError(form)
            sites[nm]=a
            return nm
        root=go(exp)
        out[d]={'parameters':params,'root':root,'sites':sites}
    return out
def write_input(pool,x):
    if isinstance(x,int):
        nm='n'+str(x);pool[nm]=x;return nm
    name='list'+str(sum(isinstance(i,list) for i in pool.values()))
    pool[name]=['tuple',[write_input(pool,i) for i in x]]
    return name
for t,inputs,expected,defs in tasks:
    pool={}
    program={'entry':'main','definitions':compile_defs(defs,pool)}
    labels=[write_input(pool,x) for x in inputs]
    for i,label in enumerate(labels,1):
        start={'batch':'visitor-a','start':t,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':1000000,'C':100000},'declarations':[],'program':program,'selection':['main','s0',1],'builtin_pool':[]}
        (p/f'{t}-{i}.json').write_text(json.dumps(start,indent=2)+'\n')
