"""Readable constructor DSL, not the interpreter. Each occurrence is written separately."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import json

@dataclass(frozen=True)
class Node:
    o: str
    a: tuple

def ast(o,*a): return Node(o,a)
def L(v): return ast('literal',v if type(v) is str else f'n{v}')
def V(v): return ast('var',v)
def C(target,*args): return ast('call',target,args)
def T(*args): return ast('tuple',args)
def K(ch,j,p): return ast('case',ch,j,p)
def A(s,ch,branches,els=None): return ast('case_of',s,ch,branches,els)
def B(tag,val,body): return ast('let',tag,val,body)
def P(op,x,y): return ast('prim',op,(x,y))
def G(xs,i): return ast('get',xs,i)
def Len(x): return ast('length',x)
def Dec(p='d'):return P('sub',V(p),L(1))
def Inc(p='d'):return P('add',V(p),L(1))
def Count(base,recur,p='d',else_recur=False):
    subject=P('compare',V(p),L(0))
    table=[(1,'eq',base)]
    if not else_recur:table.append((2,'gt',recur))
    return A(subject,'order',table,recur if else_recur else base)

def serialize(funcs):
    defs={}; picks={}
    for name,(params,term) in funcs.items():
        sites={}
        n=0
        def wr(x,env):
            nonlocal n
            sid='s'+str(n);n+=1
            sites[sid]=None
            op=x.o;a=x.a
            if op=='literal':val=[op,a[0]]
            elif op=='var':val=['local',env[a[0]]]
            elif op=='call':
                val=[op,a[0],[wr(t,env) for t in a[1]]]
                picks.setdefault((name,a[0]),[]).append(sid)
            elif op=='tuple':val=[op,[wr(t,env) for t in a[0]]]
            elif op=='case':val=[op,a[0],a[1],wr(a[2],env)]
            elif op=='let':val=[op,wr(a[1],env),wr(a[2],env|{a[0]:name+'.'+sid})]
            elif op=='case_of':
                val=[op,wr(a[0],env),a[1],[(i,wr(body,env|{p:name+'.'+sid+'.b'+str(j)})) for j,(i,p,body) in enumerate(a[2])],wr(a[3],env) if a[3] is not None else None]
            elif op=='prim':val=[op,a[0],[wr(t,env) for t in a[1]]]
            elif op in ('length','get'):val=[op,*[wr(t,env) for t in a]]
            else:raise ValueError(op)
            sites[sid]=val
            return sid
        root=wr(term,{p:name+'.'+p for p in params})
        defs[name]={'parameters':list(params),'root':root,'sites':sites}
    return {'entry':'main','definitions':defs},picks

# mode fixtures contain only the extra explicitly named input roots.
def old_tree(pool,n):
    cur='n0'
    for j in range(n+1):
        key='held' if j==n else 'hold'+str(j);pool[key]=['tuple',[cur]];cur=key
    return cur
def tag_chain(pool,n):
    pool['z0']=['case','gate',2,0,'n0']
    for j in range(1,n+1):pool['z'+str(j)]=['case','gate',2,1,'z'+str(j-1)]
    return 'z'+str(n)

LIMIT=220
FAMILIES=['T01-else','T02-nested-let','T03-root','T04-let-join',
          'T05-subject','T06-field','T07-payload','T08-arguments',
          'T09-operands','T10-other','T11-handoff','T12-duplicate']
LABELS={
'T01-else':'Selected else returns the whole function; no binder made by else.',
'T02-nested-let':'Selected arm in selected arm in let body; last call reads the outer branch binder.',
'T03-root':'Entry root is a direct self call; finite work forces exit from this otherwise nonreturning test.',
'T04-let-join':'Selected arm is a let initializer; paid read and Add follow the join.',
'T05-subject':'The subject is a self call; choosing a branch and forming its value still remain.',
'T06-field':'Tuple field contains self call, with another field and the formation pending.',
'T07-payload':'Case payload contains self call, with resolved tag formation pending.',
'T08-arguments':'Either a self call in a call operand or a chosen arm in a let/local-bridged operand.',
'T09-operands':'Arithmetic, tuple selection and length operands remain non-last (position controls).',
'T10-other':'Resolved different definitions in tail position still open a frame.',
'T11-handoff':'Atomic left-to-right staging, alternating branches, last argument reads old inner/outer/let.',
'T12-duplicate':'Two positions obtain one reference through distinct reads; buy recursive call visit two.'
}
VARIANTS={'T08-arguments':['direct','bridge'],
          'T09-operands':['left','right','get-subject','get-index','length']}
def levels(f):
    # Each long start is just large enough in the modeled relevant recurrence.
    if f in ('T01-else','T02-nested-let','T08-arguments','T10-other','T11-handoff','T12-duplicate'):return 2,63
    return 2,64

def build(family,n,mode='',grant=(1000000,100000),tag='exact'):
    pool={f'n{x}':x for x in sorted({0,1,2,3,5,7,8,9,10,11,41,n})}
    decl={'gate':2,'hold':2,'flip':2,'mark':2}
    offered='n'+str(n)
    if family=='T01-else':
        funcs={'main':(('x',),C('f',V('x'))),
            'f':(('d',),Count(T(L(0)),C('f',Dec()),else_recur=True))}
    elif family=='T02-nested-let':
        offered=tag_chain(pool,n)
        funcs={'main':(('x',),C('f',V('x'))),
            'f':(('d',),B('ahead',V('d'),A(V('ahead'),'gate',[
                (0,'data',T(V('data'))),
                (1,'rest',A(K('mark',1,L(1)),'mark',[(1,'ignore',C('f',V('rest')))],L(0)))
            ])))}
    elif family=='T03-root':
        funcs={'main':(('d',),C('main',T(V('d'))))}
    elif family=='T04-let-join':
        funcs={'main':(('d',),B('join',Count(L(0),C('main',Dec())),P('add',V('join'),L(1))))}
    elif family=='T05-subject':
        funcs={'main':(('d',),Count(K('hold',0,L(2)),A(C('main',Dec()),'hold',
              [(0,'data',K('hold',0,P('add',V('data'),L(1))))],K('hold',0,L(0)))))}
    elif family=='T06-field':
        funcs={'main':(('d',),Count(T(),T(C('main',Dec()),L(1))))}
    elif family=='T07-payload':
        funcs={'main':(('d',),Count(L(0),K('hold',0,C('main',Dec()))))}
    elif family=='T08-arguments':
        recursion=C('f',Dec())
        if mode=='bridge':
            recursion=B('got',A(K('mark',0,L(0)),'mark',[(0,'skip',recursion)],L(0)),V('got'))
        funcs={'main':(('x',),C('f',V('x'))),
               'f':(('d',),Count(L(0),C('inc',recursion))),
               'inc':(('i',),Inc('i'))}
    elif family=='T09-operands':
        call=C('main',Dec())
        base=L(0)
        if mode=='left': body=P('add',call,L(1))
        elif mode=='right':body=P('add',L(1),call)
        elif mode=='get-index':
            pool['two_slots']=['tuple',['n1','n0']];body=G(L('two_slots'),call)
        elif mode=='get-subject':
            base=L(old_tree(pool,n));body=G(call,L(0))
        elif mode=='length':base=T();body=Len(call)
        else:raise ValueError(mode)
        funcs={'main':(('d',),Count(base,body))}
    elif family=='T10-other':
        funcs={'main':(('x',),C('f',V('x'))),
               'f':(('d',),Count(T(L(2)),C('g',Dec()))),
               'g':(('d',),Count(T(L(5)),C('f',Dec())))}
    elif family=='T11-handoff':
        def go(other,arm,inner):
            return A(K('mark',0,L(7)),'mark',[(0,inner,
                C('f',Dec(),V('b'),V('a'),K('flip',other,Inc(arm)),
                  T(V(arm),V(inner),V('saved'),V('a'),V('a'))))],L(0))
        funcs={
           'main':(('x',),C('f',V('x'),L(2),L(5),K('flip',0,L(9)),T())),
           'f':(('d','a','b','token','last'),
              B('saved',L(41),Count(T(V('a'),V('b'),V('token'),V('last')),
                                    A(V('token'),'flip',[(0,'arm0',go(1,'arm0','sub0')),(1,'arm1',go(0,'arm1','sub1'))]))))
        }
    elif family=='T12-duplicate':
        funcs={'main':(('x',),C('f',V('x'),L(2),L(5))),
            'f':(('d','a','b'),Count(T(V('a'),V('b')),C('f',Dec(),V('a'),V('a'))))}
    else:raise ValueError(family)
    p,calls=serialize(funcs)
    if family=='T10-other': sel=('f',calls['f','g'][0],1)
    elif family=='T12-duplicate':sel=('f',calls['f','f'][0],2)
    elif ('f','f') in calls:sel=('f',calls['f','f'][0],1)
    elif ('main','main') in calls:sel=('main',calls['main','main'][0],1)
    else:raise AssertionError(family)
    start='-'.join(filter(None,[family,str(n),mode,tag]))
    return {'batch':'DOT0184','start':start,'context':{'admission':'A0','admission_map':'A0',
        'build':'paper-0184-not-installed','descriptors':{'canonical':'fixture-0184','hash':sha256(Path(__file__).with_name('PROFILE.md').read_bytes()).hexdigest(),'profile':'a3b-pair'},
        'export':'b','program':family,'schedule':'no-external-interruption','scope':'serial-root'},
        'pool':pool,'admissions':{'h0':offered},'offered':['h0'],'grant':dict(zip(('W','C'),grant)),
        'declarations':decl,'program':p,'selection':list(sel),'builtin_pool':[]}

def enc(d,pretty=False):
    opt={'indent':2} if pretty else {'separators':(',',':')}
    return (json.dumps(d,ensure_ascii=True,**opt)+'\n').encode('utf-8')
