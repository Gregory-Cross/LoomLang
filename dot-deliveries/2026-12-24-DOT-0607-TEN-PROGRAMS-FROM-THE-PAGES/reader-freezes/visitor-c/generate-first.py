import json
from pathlib import Path
out=Path(__file__).parent
def L(v): return ('local',v)
def N(v): return ('literal',v)
def P(op,a,b): return ('prim',op,a,b)
def G(t,i): return ('get',t,i)
def LEN(t):return ('length',t)
def C(f,*args): return ('call',f,*args)
def B(v,case,yes,no): return ('case_of',v,case,yes,no)
def E(a,b,yes,no):return B(P('compare',a,b),1,yes,no)
def LESS(a,b,yes,no):return B(P('compare',a,b),0,yes,no)
def CASE(i,x):return ('case',i,x)
def build_def(name,params,expr):
    sites={}
    def node(expr):
        key='s'+str(len(sites))
        sites[key]=None
        op,*args=expr
        if op=='local': val=[op,name+'.'+args[0]]
        elif op=='literal': val=[op,'n'+str(args[0]) if isinstance(args[0],int) else args[0]]
        elif op=='prim': val=[op,args[0],[node(args[1]),node(args[2])]]
        elif op=='get': val=[op,node(args[0]),node(args[1])]
        elif op=='length':val=[op,node(args[0])]
        elif op=='call':val=[op,args[0],[node(a) for a in args[1:]]]
        elif op=='case_of': val=[op,node(args[0]),'order',[[args[1],node(args[2])]],node(args[3])]
        elif op=='case':val=[op,'option',args[0],node(args[1])]
        else: raise ValueError(op)
        sites[key]=val
        return key
    root=node(expr)
    return {'parameters':params,'root':root,'sites':sites}
def D(params,expr):return (params,expr)
def field(i):return G(L('x'),N(i))
def main(expr):return D(['x'],expr)
def save(num,inputs,defs):
    pool={f'n{i}':i for i in (0,1,2,3,7)}
    pool['empty']=['tuple',[]]
    def put(x):
        if isinstance(x,int):
            pool[f'n{x}']=x
            return f'n{x}'
        if not x:return 'empty'
        vv=['tuple',[put(y) for y in x]]
        for k,v in pool.items():
            if v==vv:return k
        name=f't{len(pool)}';pool[name]=vv;return name
    inames=[put(x) for x in inputs]
    doc={'batch':'visitor-c','start':f'T{num:02d}','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':inames[0]},'offered':['input'],'grant':{'W':1000000,'C':100000},'declarations':[],'program':{'entry':'main','definitions':{k:build_def(k,*v) for k,v in defs.items()}},'selection':['main','s0',1],'builtin_pool':[]}
    for i,inputname in enumerate(inames,1):
        doc['admissions']['input']=inputname
        (out/f'T{num:02d}-input{i}-try1.json').write_text(json.dumps(doc,indent=2)+'\n')
save(1,[[7,11],[13,4]],{'main':main(P('add',field(0),P('sub',field(1),field(0))))})
save(2,[[4,7],[0,9]],{'main':main(P('add',P('mul',N(3),field(0)),P('mul',N(2),field(1))))})
save(3,[[17,5],[7,0]],{'main':main(E(field(1),N(0),N(0),C('ceil',P('divmod',field(0),field(1))))),'ceil':D(['qr'],E(G(L('qr'),N(1)),N(0),G(L('qr'),N(0)),P('add',G(L('qr'),N(0)),N(1))))})
save(4,[[90,2],[1,5]],{'main':main(P('and',P('shr',field(0),field(1)),N(7)))})
save(5,[0,9],{'main':main(E(L('x'),N(0),CASE(0,N('empty')),CASE(1,P('sub',L('x'),N(1)))))})
save(6,[[0,1,2,3,8,9],[]],{'main':main(C('walk',N(0),N(0),L('x'),LEN(L('x')))),'walk':D(['i','total','xs','n'],LESS(L('i'),L('n'),C('walk',P('add',L('i'),N(1)),P('add',L('total'),P('and',G(L('xs'),L('i')),N(1))),L('xs'),L('n')),L('total')))})
save(7,[45,0],{'main':main(C('count',L('x'),N(0))),'count':D(['n','total'],E(L('n'),N(0),L('total'),C('count',P('shr',L('n'),N(1)),P('add',L('total'),P('and',L('n'),N(1))))))})
save(8,[[48,18],[0,0]],{'main':main(C('gcd',field(0),field(1))),'gcd':D(['a','b'],E(L('b'),N(0),L('a'),C('gcd',L('b'),G(P('divmod',L('a'),L('b')),N(1)))))})
save(9,[[1,2,3,2,1],[1,2]],{'main':main(C('pal',N(0),P('sub',LEN(L('x')),N(1)),L('x'))),'pal':D(['i','j','xs'],LESS(L('i'),L('j'),E(G(L('xs'),L('i')),G(L('xs'),L('j')),C('pal',P('add',L('i'),N(1)),P('sub',L('j'),N(1)),L('xs')),N(0)),N(1)))})
save(10,[[17,5,3,2],[17,5,2,7]],{'main':main(LESS(N(0),field(1),LESS(field(3),field(1),E(field(0),P('add',P('mul',field(1),field(2)),field(3)),N(1),N(0)),N(0)),N(0)))})
