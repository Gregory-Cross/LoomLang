"""Packed sorting checker E4 AST, deterministic source generator."""
import json,sys
from pathlib import Path
defs={}
def L(x):return ('local',x)
def N(x):return ('literal',str(x) if isinstance(x,str) else ('zero','one','two','three','four')[x])
def P(o,a,b):return ('prim',o,a,b)
def C(f,*a):return ('call',f,*a)
def G(a,b):return ('get',a,b)
def Len(a):return ('length',a)
def T(*a):return ('tuple',*a)
def I(c,y,n):return ('if',c,y,n)
def Let(x,v,b):return ('let',x,v,b)
def Case(tag,i,p):return ('case',tag,i,p)
def eq(a,b):return C('eq',a,b)
def lt(a,b):return C('lt',a,b)
def Add(a,b):return P('add',a,b)
def Sub(a,b):return P('sub',a,b)
def Shl(a,b):return P('shl',a,b)
def Shr(a,b):return P('shr',a,b)
def A(a,b):return P('and',a,b)
def O(a,b):return P('or',a,b)
def X(a,b):return P('xor',a,b)
def Guards(xs,y,n):return y if not xs else I(xs[0],Guards(xs[1:],y,n),n)
def Head(a):return G(a,N(0))
def Tail(a):return G(a,N(1))
def make(name,params,tree):
    sites={}
    def add(x,env):
        t='s'+str(len(sites));sites[t]=None;op=x[0]
        def f(y):return add(y,env)
        if op=='local':row=['local',name+'.'+env[x[1]]]
        elif op=='literal':row=['literal',x[1]]
        elif op=='prim':row=['prim',x[1],[f(x[2]),f(x[3])]]
        elif op=='call':row=['call',x[1],[f(a) for a in x[2:]]]
        elif op=='get':row=['get',f(x[1]),f(x[2])]
        elif op=='length':row=['length',f(x[1])]
        elif op=='tuple':row=['tuple',[f(a) for a in x[1:]]]
        elif op=='case':row=['case',x[1],x[2],f(x[3])]
        elif op=='if':row=['case_of',f(P('compare',x[1],N(1))),'order',[[1,f(x[2])]],f(x[3])]
        elif op=='let':row=['let',f(x[2]),add(x[3],dict(env,**{x[1]:t}))]
        else:raise ValueError(op)
        sites[t]=row;return t
    root=add(tree,{p:p for p in params});defs[name]={'parameters':params,'root':root,'sites':sites}
for name,j in [('eqResult',1),('ltResult',0)]:
    defs[name]={'parameters':['x'],'rules':[{'patterns':[['con','order',j,[]]],'body':'yes'},{'patterns':[['var','v']],'body':'no'}],'sites':{'yes':['literal','one'],'no':['literal','zero']}}
a,b,c,d,i,j,h,n,Nn,v,span,cols,net,s,k,mask,lo,hi,row=map(L,['a','b','c','d','i','j','h','n','N','v','span','cols','net','s','k','mask','lo','hi','row'])
make('eq',['a','b'],C('eqResult',P('compare',a,b)))
make('lt',['a','b'],C('ltResult',P('compare',a,b)))
# repeat(v,span,N): double the existing block while span<N.
make('repeat',['v','span','N'],I(lt(span,Nn),C('repeat',O(v,Shl(v,span)),Add(span,span),Nn),v))
make('column',['h','N'],C('repeat',Shl(Sub(Shl(N(1),h),N(1)),h),Add(h,h),Nn))
# build(n,N,cols) descends from n-1 to zero; result order is 0..n-1
make('build',['n','N','cols'],I(eq(n,N(0)),cols,Let('i',Sub(n,N(1)),C('build',i,Nn,T(C('column',Shl(N(1),i),Nn),cols)))))
make('at',['cols','i'],I(eq(i,N(0)),Head(cols),C('at',Tail(cols),Sub(i,N(1)))))
make('put',['cols','i','v'],I(eq(i,N(0)),T(v,Tail(cols)),T(Head(cols),C('put',Tail(cols),Sub(i,N(1)),v))))
make('step',['cols','i','j'],Let('a',C('at',cols,i),Let('b',C('at',cols,j),C('put',C('put',cols,i,A(a,b)),j,O(a,b)))))
make('valid',['n','net','s','k'],I(eq(k,s),N(1),Let('row',G(net,k),
 I(eq(Len(row),N(2)),Let('i',Head(row),Let('j',Tail(row),Guards([lt(i,j),lt(j,n)],C('valid',n,net,s,Add(k,N(1))),N(0)))),N(0)))))
make('apply',['cols','net','s','k'],I(eq(k,s),cols,Let('row',G(net,k),C('apply',C('step',cols,Head(row),Tail(row)),net,s,Add(k,N(1))))))
# inspect adjacent columns: a & (all xor b) contributes bad inputs.
make('bad',['cols','n','mask','v'],I(lt(n,N(2)),v,Let('a',Head(cols),Let('b',Head(Tail(cols)),C('bad',Tail(cols),Sub(n,N(1)),mask,O(v,A(a,X(mask,b))))))))
# mask positive, width within span (power of 2); locate least set.
make('find',['mask','span','lo'],I(eq(span,N(1)),lo,Let('h',Shr(span,N(1)),Let('v',A(mask,Sub(Shl(N(1),h),N(1))),I(eq(v,N(0)),C('find',Shr(mask,h),h,Add(lo,h)),C('find',v,h,lo))))))
make('answer',['mask','N'],I(eq(mask,N(0)),Case('sorting',0,N('empty')),Case('sorting',1,C('find',mask,Nn,N(0)))))
make('run',['n','net','s'],Let('N',Shl(N(1),n),Let('cols',C('apply',C('build',n,Nn,N('empty')),net,s,N(0)),C('answer',C('bad',cols,n,Sub(Shl(N(1),Nn),N(1)),N(0)),Nn))))
# input n natural (self compare), net tuple length natural; malformed invalid truth.0
v=L('v')
bad=N('false')
make('check',['v'],I(eq(Len(v),N(2)),Let('n',Head(v),Let('net',Tail(v),Let('s',Len(net),Guards([eq(n,n),eq(s,s),C('valid',n,net,s,N(0))],C('run',n,net,s),bad)))),bad))

# Circuit extension, keeps all original 17 definitions in exact order.
op,a,b,n,Nn,v,i,k,s,net,cols,mask,va,vb,sa,sb,allm,row=map(L,['op','a','b','n','N','v','i','k','s','net','cols','mask','va','vb','sa','sb','all','row'])
make('gateValid',['n','net','s','k'],I(eq(k,s),N(1),
 Let('row',G(net,k),I(eq(Len(row),N(3)),
 Let('op',G(row,N(0)),Let('a',G(row,N(1)),Let('b',G(row,N(2)),
 Guards([lt(op,N(4)),lt(a,Add(n,k)),lt(b,Add(n,k))],
 I(eq(op,N(3)),I(eq(a,b),C('gateValid',n,net,s,Add(k,N(1))),N(0)),C('gateValid',n,net,s,Add(k,N(1)))),N(0))))),N(0)))))
make('gateOp',['op','a','b','all'],I(eq(op,N(0)),A(a,b),I(eq(op,N(1)),O(a,b),I(eq(op,N(2)),X(a,b),X(a,allm)))))
make('inputs',['i','n','N','cols'],I(eq(i,n),cols,C('inputs',Add(i,N(1)),n,Nn,T(C('column',Shl(N(1),i),Nn),cols))))
make('gates',['n','net','s','k','cols','all'],I(eq(k,s),cols,
 Let('row',G(net,k),Let('a',C('at',cols,Sub(Sub(Add(n,k),N(1)),G(row,N(1)))),
 Let('b',C('at',cols,Sub(Sub(Add(n,k),N(1)),G(row,N(2)))),
 C('gates',n,net,s,Add(k,N(1)),T(C('gateOp',G(row,N(0)),a,b,allm),cols),allm))))))
make('canswer',['mask','N'],I(eq(mask,N(0)),Case('circuit',0,N('empty')),Case('circuit',1,C('find',mask,Nn,N(0)))))
make('crun',['n','va','vb','sa','sb'],Let('N',Shl(N(1),n),Let('all',Sub(Shl(N(1),Nn),N(1)),
 Let('cols',C('inputs',N(0),n,Nn,N('empty')),
 Let('a',Head(C('gates',n,va,sa,N(0),cols,allm)),Let('b',Head(C('gates',n,vb,sb,N(0),cols,allm)),C('canswer',X(a,b),Nn)))))))
bad=N('false')
make('circuit',['v'],I(eq(Len(v),N(3)),Let('n',G(v,N(0)),Let('va',G(v,N(1)),Let('vb',G(v,N(2)),Let('sa',Len(va),Let('sb',Len(vb),
 Guards([lt(N(0),n),eq(sa,sa),eq(sb,sb),C('gateValid',n,va,sa,N(0)),C('gateValid',n,vb,sb,N(0))],C('crun',n,va,vb,sa,sb),bad)))))),bad))
doc={'program':{'entry':'circuit','definitions':defs},'declarations':[['sorting',2],['circuit',2]],'builtin_pool':['empty','none'],'pool':{'zero':0,'one':1,'two':2,'three':3,'four':4,'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'false':['case','truth',2,0,'empty']}}
Path(sys.argv[1]).write_text(json.dumps(doc,indent=2)+'\n')
print(len(defs),'definitions',sum(len(x['sites']) for x in defs.values()),'sites')
