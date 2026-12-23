"""Generate the same E3 AST for every n. Macro expansion only; no host counting."""
import json
from pathlib import Path
D={}
def V(x):return ('local',x)
def L(x):return ('literal',x)
def Q(f,*a):return ('call',f,a)
def T(*x):return ('tuple',x)
def G(x,i):return ('get',x,L(i))
def Len(x):return ('length',x)
def Add(a,b):return ('prim','add',a,b)
def Sub(a,b):return ('prim','sub',a,b)
def Let(x,a,b):return ('let',x,a,b)
def Eq(a,b,y,n):return ('if',a,b,1,y,n)
def Lt(a,b,y,n):return ('if',a,b,0,y,n)
def C(h,t):return T(h,t)
def Nil():return L('empty')
def Empty(x,y,n):return Eq(Len(x),L(0),y,n)
def Head(x):return G(x,0)
def Tail(x):return G(x,1)
def F(name,params,body):D[name]=(params.split(),body)
# list primitives and half-plane neighbors
F('member','x s',Empty(V('s'),L(0),Eq(V('x'),Head(V('s')),L(1),Q('member',V('x'),Tail(V('s'))))))
F('lsize','s z',Empty(V('s'),V('z'),Q('lsize',Tail(V('s')),Add(V('z'),L(1)))))
F('neighbors','x',C(Add(V('x'),L(1)),C(Add(V('x'),L(64)),C(Sub(V('x'),L(1)),C(Sub(V('x'),L(64)),Nil())))))
F('offer','x s u f',Lt(V('x'),L(2048),V('u'),
 Eq(Q('member',V('x'),V('s')),L(1),V('u'),
 Eq(Q('member',V('x'),V('u')),L(1),V('u'),
 Eq(Q('member',V('x'),V('f')),L(1),V('u'),C(V('x'),V('u')))))))
F('grow','a s u f',Empty(V('a'),V('u'),
 Q('grow',Tail(V('a')),V('s'),Q('offer',Head(V('a')),V('s'),V('u'),V('f')),V('f'))))
# Exposed-edge count
F('exposed','a s z',Empty(V('a'),V('z'),
 Q('exposed',Tail(V('a')),V('s'),Add(V('z'),Sub(L(1),Q('member',Head(V('a')),V('s')))))))
F('perimeter','a s z',Empty(V('a'),V('z'),
 Q('perimeter',Tail(V('a')),V('s'),Add(V('z'),Q('exposed',Q('neighbors',Head(V('a'))),V('s'),L(0))))))
# BFS of S minus r. todo and seen. mark at enqueue.
F('push','a s r todo seen',Empty(V('a'),T(V('todo'),V('seen')),
 Let('x',Head(V('a')),
  Eq(V('x'),V('r'),Q('push',Tail(V('a')),V('s'),V('r'),V('todo'),V('seen')),
  Eq(Q('member',V('x'),V('s')),L(0),Q('push',Tail(V('a')),V('s'),V('r'),V('todo'),V('seen')),
  Eq(Q('member',V('x'),V('seen')),L(1),Q('push',Tail(V('a')),V('s'),V('r'),V('todo'),V('seen')),
  Q('push',Tail(V('a')),V('s'),V('r'),C(V('x'),V('todo')),C(V('x'),V('seen')))))))))
F('flood','todo seen s r',Empty(V('todo'),Q('lsize',V('seen'),L(0)),
 Let('z',Q('push',Q('neighbors',Head(V('todo'))),V('s'),V('r'),Tail(V('todo')),V('seen')),
 Q('flood',G(V('z'),0),G(V('z'),1),V('s'),V('r')))))
F('onecut','n s r',Eq(V('n'),L(1),L(0),
 Let('x',Eq(Head(V('s')),V('r'),Head(Tail(V('s'))),Head(V('s'))),
 Let('singleton',C(V('x'),Nil()),
 Eq(Q('flood',V('singleton'),V('singleton'),V('s'),V('r')),Sub(V('n'),L(1)),L(0),L(1))))))
F('cuts','a n s z',Empty(V('a'),V('z'),
 Q('cuts',Tail(V('a')),V('n'),V('s'),Add(V('z'),Q('onecut',V('n'),V('s'),Head(V('a')))))))
# histogram association list of triples, prefix restoration; order irrelevant
F('restore','pre h',Empty(V('pre'),V('h'),Q('restore',Tail(V('pre')),C(Head(V('pre')),V('h')))))
F('bump','p c h pre',Empty(V('h'),Q('restore',V('pre'),C(T(V('p'),V('c'),L(1)),Nil())),
 Let('row',Head(V('h')),
 Eq(G(V('row'),0),V('p'),
 Eq(G(V('row'),1),V('c'),Q('restore',V('pre'),C(T(V('p'),V('c'),Add(G(V('row'),2),L(1))),Tail(V('h')))),
 Q('bump',V('p'),V('c'),Tail(V('h')),C(V('row'),V('pre')))),
 Q('bump',V('p'),V('c'),Tail(V('h')),C(V('row'),V('pre')))))))
F('score','n s h',Q('bump',Q('perimeter',V('s'),V('s'),L(0)),Q('cuts',V('s'),V('n'),V('s'),L(0)),V('h'),Nil()))
# pending stack records sibling states (k,s,u,f); no call stack for search
F('step','n k s u f pending h',Empty(V('u'),Empty(V('pending'),V('h'),Let('z',Head(V('pending')),Q('step',V('n'),G(V('z'),0),G(V('z'),1),G(V('z'),2),G(V('z'),3),Tail(V('pending')),V('h')))),
 Let('x',Head(V('u')),Let('rest',Tail(V('u')),
 Let('p',C(T(V('k'),V('s'),V('rest'),C(V('x'),V('f'))),V('pending')),
 Let('ss',C(V('x'),V('s')),Let('kk',Add(V('k'),L(1)),
 Eq(V('kk'),V('n'),Q('step',V('n'),V('k'),V('s'),Nil(),V('f'),V('p'),Q('score',V('n'),V('ss'),V('h'))),
 Q('step',V('n'),V('kk'),V('ss'),Q('grow',Q('neighbors',V('x')),V('ss'),V('rest'),V('f')),V('f'),V('p'),V('h'))))))))))
F('main','n',Let('s',C(L(2048),Nil()),
 Eq(V('n'),L(1),Q('score',V('n'),V('s'),Nil()),
 Q('step',V('n'),L(1),V('s'),C(L(2049),C(L(2112),Nil())),Nil(),Nil(),Nil()))))
# Expand to PI/E3 sites, fresh per written occurrence (no sharing).
def definitions():
    defs={}; pool={'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
    def lit(x):
        if x=='empty':return x
        name='n'+str(x);pool[name]=x;return name
    for name,(params,body) in D.items():
        sites={};counter=0
        def emit(expr,scope):
            nonlocal counter
            counter+=1;site='s'+str(counter);op,*a=expr
            sub=lambda x: emit(x,scope)
            if op=='local':node=['local',scope[a[0]]]
            elif op=='literal':node=['literal',lit(a[0])]
            elif op=='let':
                x,i,b=a;node=['let',sub(i),emit(b,dict(scope,**{x:name+'.'+site}))]
            elif op=='if':
                x,y,tag,pos,neg=a
                node=['case_of',sub(('prim','compare',x,y)),'order',[[tag,sub(pos)]],sub(neg)]
            elif op=='prim':node=['prim',a[0],[sub(a[1]),sub(a[2])]]
            elif op=='tuple':node=['tuple',[sub(x) for x in a[0]]]
            elif op=='call':
                assert len(D[a[0]][0])==len(a[1])>0
                node=['call',a[0],[sub(x) for x in a[1]]]
            elif op=='get':node=['get',sub(a[0]),sub(a[1])]
            elif op=='length':node=['length',sub(a[0])]
            else:raise ValueError(expr)
            sites[site]=node;return site
        root=emit(body,{p:name+'.'+p for p in params})
        defs[name]={'parameters':params,'sites':sites,'root':root}
    return defs,pool
DIGEST='e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e'
def start(n):
    defs,pool=definitions()
    pool['n'+str(n)]=n
    return {'batch':'Dot0297','start':'n'+str(n),'context':{'admission':'draft','admission_map':'n'+str(n),'build':'not-run','descriptors':{'canonical':'E3','hash':DIGEST,'profile':'a3b-pair'},'export':'b','program':'polyominoes-E3-draft','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'H0':'n'+str(n)},'offered':['H0'],'grant':{},'declarations':[],'program':{'entry':'main','definitions':defs},'selection':['main','entry',1],'builtin_pool':['empty','none']}
if __name__=='__main__':
    for n in range(1,7):
        Path('start-'+str(n)+'.json').write_text(json.dumps(start(n),separators=(',',':'))+'\n')
    print('definitions',len(D),'sites',sum(len(d['sites']) for d in definitions()[0].values()))
