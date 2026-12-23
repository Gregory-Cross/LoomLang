import json
from pathlib import Path
P=Path(__file__).parent
def L(n):return ('literal',n)
def V(n):return ('local',n)
def T(*a):return ('tuple',a)
def K(c,j,v):return ('case',c,j,v)
def B(op,a,b):return ('prim',op,a,b)
def G(a,b):return ('get',a,b)
def H(a):return ('length',a)
def E(a,fun):return ('let',a,fun)
def A(s,c,arms,otherwise=None):return ('case_of',s,c,arms,otherwise)
def F(f,*a):return ('call',f,a)
def twice(a,b=None):return T(a,a if b is None else b)
def seq(a,b):return E(a,lambda _:b)
def branch(op,zero,more):
    return A(op,'order',[(0,lambda _:zero),(1,lambda _:zero),(2,lambda _:more)])
def doc(i,label,body, pool=None, input='u', grant=(10000,1000), helpers=None, stop=None):
    pool= {'u':1,'b':2,'c':4} if pool is None else pool
    def definition(f,params,expr,rules=None):
        sites={}; index=0
        def add(e):
            nonlocal index
            index+=1;s='s'+str(index);tag=e[0]
            if tag in ('literal','local'):node=list(e)
            elif tag=='tuple':node=[tag,[add(x) for x in e[1]]]
            elif tag=='case':node=[tag,e[1],e[2],add(e[3])]
            elif tag=='prim':
                if e[1]=='repeat-add':
                    a=add(e[2]);node=[tag,'add',[a,a]]
                else:node=[tag,e[1],[add(e[2]),add(e[3])]]
            elif tag=='get': node=[tag,add(e[1]),add(e[2])]
            elif tag=='length':node=[tag,add(e[1])]
            elif tag=='let':node=[tag,add(e[1]),add(e[2](V(f+'.'+s)))]
            elif tag=='case_of':
                node=[tag,add(e[1]),e[2],[[j,add(b(V(f+'.'+s+'.b'+str(k))))] for k,(j,b) in enumerate(e[3])],add(e[4]) if e[4]!=None else None]
            elif tag=='call':node=[tag,e[1],[add(a) for a in e[2]]]
            else:raise ValueError(tag)
            sites[s]=node;return s
        if rules is None:root=add(expr); return {'parameters':params,'sites':sites,'root':root}
        out=[{'patterns':patterns,'body':add(b)} for patterns,b in rules]
        return {'parameters':params,'sites':sites,'rules':out}
    # Generic root selection: actual first paid top.entry. Stops use specified priced root occurrence.
    defs={'main':definition('main',['x'],body)}
    for key, val in (helpers or {}).items(): defs[key]=definition(key,*val)
    schedule='no-external-interruption'
    if stop:
        schedule={'selection':['main',defs['main']['root'],1],'after':stop,'cause':'scheduled-test'}
    return {'batch':'D0288','start':f'N{i:02d}-{label}','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P'+str(i),'schedule':schedule,'scope':'serial-root'},'pool':pool,'admissions':{'offer':input},'offered':['offer'],'grant':{'W':grant[0],'C':grant[1]},'declarations':[['q',2]],'program':{'entry':'main','definitions':defs},'selection':['main','entry',1],'builtin_pool':[]}
def cases():
    a=B('add',L('u'),L('b')); z=B('sub',L('u'),L('b')); k=K('q',0,a); e=T();n=K('option',0,e)
    H1={'id':(['x'],V('id.x'),None)}
    # Self recursion with a compare on obtained locals, not direct analysis operands.
    loop=A(B('compare',V('loop.x'),L('u')),'order',[(0,lambda _:V('loop.x')),(1,lambda _:V('loop.x')),(2,lambda _:F('loop',B('sub',V('loop.x'),L('u'))))])
    r={'rule':(['x'],None,[([['con','q',0,[['var','p']]]],V('rule.r0.p')),([['var','p']],V('rule.r1.p'))])}
    rfail={'rule':(['x'],None,[([['con','q',0,[]]],L('u'))])}
    return [
    doc(1,'hit-natural',twice(a)),
    doc(2,'die-reform',seq(F('discard',a),a),helpers={'discard':(['x'],L('u'),None)}),
    doc(3,'seeded-hit',B('add',L('b'),L('b'))),
    doc(4,'computed-zero',twice(z)),
    doc(5,'seed-zero',twice(z),pool={'u':1,'b':2,'c':4,'z':0}),
    doc(6,'empty-hit',twice(e)),
    doc(7,'explicit-none',twice(n)),
    doc(8,'none-select',H(L('u'))),
    doc(9,'rooted-compound',T(L('u')),pool={'u':1,'b':2,'c':4,'one':['tuple',['u']]},input='one'),
    doc(10,'unrooted-compound',T(L('u')),pool={'u':1,'b':2,'c':4,'one':['tuple',['u']]}),
    doc(11,'nested-equal',twice(T(a))),
    doc(12,'case-equal',twice(k)),
    doc(13,'order-equal',twice(B('compare',a,a))),
    doc(14,'get-alias',G(T(a,a),L('u'))),
    doc(15,'get-outside',G(T(a),L('c'))),
    doc(16,'length-staged',twice(H(T(a)))),
    doc(17,'let-reuse',E(a,lambda q:T(q,q))),
    doc(18,'prim-repeat',B('repeat-add',a,a)),
    doc(19,'call-forward',twice(F('id',a)),helpers=H1),
    doc(20,'tail-loop',F('loop',L('c')),helpers={'loop':(['x'],loop,None)}),
    doc(21,'analysis-payload',A(k,'q',[(0,lambda x:T(x,x)),(1,lambda x:x)])),
    doc(22,'outside-subject',A(a,'q',[(0,lambda x:x)],L('b'))),
    doc(23,'match-payload',F('rule',k),helpers=r),
    doc(24,'unmatched',F('rule',k),helpers=rfail),
    doc(25,'work-refusal',a,grant=(3,10)),
    doc(26,'construction-refusal',a,grant=(100,0)),
    doc(27,'before-quote',a,stop='before-quote'),
    doc(28,'hold',T(a),stop='hold'),
    doc(29,'commit',T(a),stop='commit'),
    doc(30,'two-live-origins',E(a,lambda p:E(a,lambda q:T(T(p),T(q)))))
    ]
if __name__=='__main__':
    (P/'DOCUMENTS.jsonl').write_text(''.join(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n' for d in cases()))
