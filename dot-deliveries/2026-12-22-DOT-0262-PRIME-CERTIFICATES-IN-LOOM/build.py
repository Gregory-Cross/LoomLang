import json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
R=P.parent
bindings=json.loads((R/'public-inputs.json').read_bytes())
for r in bindings['files']:
    assert hashlib.sha256((R/'inputs'/r['path']).read_bytes()).hexdigest()==r['sha256']
def V(x):return ('v',x)
def L(x):return ('l',x)
def C(f,*args):return ('call',f,args)
def Pr(op,a,b):return ('prim',op,(a,b))
def T(*args):return ('tuple',args)
def G(t,i):return ('get',(t,i))
def Len(t):return ('length',(t,))
def Let(v,x,y):return ('let',v,x,y)
def If(p,x,y):return ('if',p,x,y)
def and_(p,q):return If(p,q,L('false'))
def not_(p):return If(p,L('false'),L('true'))
def eq(a,b):return C('eq',a,b)
def lt(a,b):return C('lt',a,b)
def inc(a):return Pr('add',a,L('one'))
def dbl(a):return Pr('add',a,a)
def sub(a,b):return Pr('sub',a,b)
def isNat(a):return eq(a,a)
def nv(n):return L(['zero','one','two','three'][n])
defs={}
def plain(name,params,expr):defs[name]=(params,expr)
def rules(name,params,r):defs[name]=(params,('rules',r))
def var(x):return ['var',x]
def con(c,j,v=None):return ['con',c,j,[] if v is None else [var(v)]]
rules('isEq',['o'],[([con('order',1)],L('true')),([var('u')],L('false'))])
rules('isLt',['o'],[([con('order',0)],L('true')),([var('u')],L('false'))])
plain('eq',['a','b'],C('isEq',Pr('compare',V('a'),V('b'))))
plain('lt',['a','b'],C('isLt',Pr('compare',V('a'),V('b'))))
def chain(items,body):
    for var,init in reversed(items):body=Let(var,init,body)
    return body
def all_(ps):
    r=L('true')
    for p in reversed(ps):r=and_(p,r)
    return r
def allif(ps,yes,no):return If(all_(ps),yes,no)
# Positive natural divisor: recursive division by doubling divisor then undo one binary digit.
divbody=chain([('pair',C('divN',V('n'),dbl(V('d')))),('q',G(V('pair'),nv(0))),('r',G(V('pair'),nv(1)))],
 If(lt(V('r'),V('d')),T(dbl(V('q')),V('r')),T(inc(dbl(V('q'))),sub(V('r'),V('d')))))
plain('divN',['n','d'],If(eq(V('d'),nv(0)),T(nv(0),V('n')),If(lt(V('n'),V('d')),T(nv(0),V('n')),divbody)))
mulbody=chain([('pair',C('divN',V('b'),nv(2))),('q',G(V('pair'),nv(0))),('r',G(V('pair'),nv(1))),('t',C('mulN',V('a'),V('q')))],
 If(eq(V('r'),nv(0)),dbl(V('t')),Pr('add',dbl(V('t')),V('a'))))
plain('mulN',['a','b'],If(eq(V('b'),nv(0)),nv(0),mulbody))
plain('remN',['n','d'],Let('p',C('divN',V('n'),V('d')),G(V('p'),nv(1))))
powbody=chain([('er',C('divN',V('e'),nv(2))),('e2',G(V('er'),nv(0))),('odd',G(V('er'),nv(1))),('h',C('powN',V('a'),V('e2'),V('p'))),
 ('s',C('remN',C('mulN',V('h'),V('h')),V('p')))],
 If(eq(V('odd'),nv(0)),V('s'),C('remN',C('mulN',V('s'),V('a')),V('p'))))
plain('powN',['a','e','p'],If(eq(V('e'),nv(0)),nv(1),powbody))
rules('cert',['c'],[([con('pratt',0)],nv(2)),([con('pratt',1,'t')],C('node',V('t'))),([var('bad')],nv(0))])
nodegood=Let('m',sub(V('p'),nv(1)),If(eq(C('powN',V('a'),V('m'),V('p')),nv(1)),
 If(C('scan',V('f'),V('p'),V('a'),V('m'),V('m'),nv(2)),V('p'),nv(0)),nv(0)))
nodebody=chain([('p',G(V('t'),nv(0))),('a',G(V('t'),nv(1))),('f',G(V('t'),nv(2)))],
 allif([isNat(V('p')),isNat(V('a')),lt(nv(2),V('p')),lt(nv(1),V('a')),lt(V('a'),V('p'))],nodegood,nv(0)))
plain('node',['t'],If(eq(Len(V('t')),nv(3)),nodebody,nv(0)))
rules('scan',['fs','p','a','m','k','lo'],[
 ([con('factors',0),var('p'),var('a'),var('m'),var('k'),var('lo')],eq(V('k'),nv(1))),
 ([con('factors',1,'t'),var('p'),var('a'),var('m'),var('k'),var('lo')],C('scanNode',V('t'),V('p'),V('a'),V('m'),V('k'),V('lo'))),
 ([var(x) for x in ('fs','p','a','m','k','lo')],L('false'))])
scanAfter=chain([('er',C('divN',V('m'),V('q'))),('e',G(V('er'),nv(0))),('rr',G(V('er'),nv(1)))],
 allif([eq(V('rr'),nv(0)),not_(eq(C('powN',V('a'),V('e'),V('p')),nv(1)))],
 C('scan',V('tail'),V('p'),V('a'),V('m'),V('k1'),V('q')),L('false')))
scanDiv=chain([('kr',C('divN',V('k'),V('q'))),('k1',G(V('kr'),nv(0))),('r',G(V('kr'),nv(1)))],
 allif([eq(V('r'),nv(0)),lt(nv(0),V('k1'))],scanAfter,L('false')))
scanBody=chain([('ch',G(V('t'),nv(0))),('tail',G(V('t'),nv(1))),('q',C('cert',V('ch')))],
 allif([not_(lt(V('q'),V('lo'))),lt(V('q'),V('p'))],scanDiv,L('false')))
plain('scanNode',['t','p','a','m','k','lo'],If(eq(Len(V('t')),nv(2)),scanBody,L('false')))
plain('main',['certificate'],lt(nv(1),C('cert',V('certificate'))))
# Make every call argument and every primitive/get/length operand a new local read via
# nested let bindings. No primitive/GET/length operand is a live direct analysis; each
# call position has its own paid read, regardless of initializer route.
def encode(all_defs):
    out={}
    for name,(params,expr) in all_defs.items():
        sites={}
        num=[0]
        def fresh():
            num[0]+=1
            return 's'+str(num[0])
        def put(k,node):
            assert k not in sites;sites[k]=node;return k
        def emit(e,env):
            o=e[0]
            k=fresh()
            if o=='v':return put(k,['local',env[e[1]]])
            if o=='l':return put(k,['literal',e[1]])
            if o=='let':
                init=emit(e[2],env); body=emit(e[3],dict(env,**{e[1]:name+'.'+k}))
                return put(k,['let',init,body])
            if o=='if':
                subj=emit(e[1],env); true=emit(e[2],env); false=emit(e[3],env)
                return put(k,['case_of',subj,'truth',[[0,false],[1,true]],None])
            if o=='tuple':return put(k,['tuple',[emit(x,env) for x in e[1]]])
            if o=='call' or o=='prim' or o=='get' or o=='length' or o=='newprim':
                args=e[2] if o in ('call','prim','newprim') else e[1]
                letkeys=[k]+[fresh() for _ in args[1:]]
                inits=[emit(x,env) for x in args]
                localids=[put(fresh(),['local',name+'.'+lk]) for lk in letkeys]
                opid=fresh()
                if o=='call':put(opid,['call',e[1],localids])
                elif o in ('prim','newprim'):put(opid,['prim',e[1],localids])
                else:put(opid,[o,*localids])
                body=opid
                for lk,init in reversed(list(zip(letkeys,inits))):
                    body=put(lk,['let',init,body])
                return body
            raise ValueError(e)
        def vars_in(p):
            if p[0]=='var':yield p[1]
            else:
                for ch in p[3]:yield from vars_in(ch)
        if expr[0]=='rules':
            rr=[]
            for i,(pats,bod) in enumerate(expr[1]):
                v=[x for p in pats for x in vars_in(p)]
                assert len(v)==len(set(v))
                env={x:f'{name}.r{i}.{x}' for x in v}
                rr.append({'patterns':pats,'body':emit(bod,env)})
            out[name]={'parameters':params,'sites':sites,'rules':rr}
        else:
            root=emit(expr,{p:f'{name}.{p}' for p in params})
            out[name]={'parameters':params,'sites':sites,'root':root}
    return {'entry':'main','definitions':out}
def future_defs():
    d=dict(defs)
    # Same abstract helper contracts. Keep divN zero handling ordinary and only invoke future positive primitive.
    d['divN']=(['n','d'],If(eq(V('d'),nv(0)),T(nv(0),V('n')),('newprim','divmod',(V('n'),V('d')))))
    d['mulN']=(['a','b'],('newprim','mul',(V('a'),V('b'))))
    return d
for path,d in [('PROGRAM-E3.json',defs),('PROGRAM-FUTURE-NOT-E3.json',future_defs())]:
    g=encode(d)
    (P/path).write_text(json.dumps(g,separators=(',',':'))+'\n')
    print(path,len(g['definitions']),sum(len(d['sites']) for d in g['definitions'].values()))
print('input hashes',len(bindings['files']))
