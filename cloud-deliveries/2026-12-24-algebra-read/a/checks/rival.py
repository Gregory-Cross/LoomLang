"""A rival for program 23 that solves the equations itself, written to be cheap: elimination in whole numbers with exact division
(Bareiss), rows as chains so that nothing is looked up twice, zeros above the pivot skipped, and at the end numbers w over one d.
For square systems with one solution. It answers with the solution, so nobody need bring evidence."""
import json
import gen
from gen import written
def program():
    V=lambda n:('local',n);K=lambda n:('literal',n);C=lambda f,*a:('call',f,a);P=lambda o,a,b:('prim',o,a,b);G=lambda t,i:('get',t,K(('zero','one','two')[i]))
    LET=lambda x,a,b:('let',x,a,b);ON=lambda e,c,*arms:('case_of',e,c,arms);T=lambda *a:('tuple',list(a));CAS=lambda j,a:('case','signed',j,a)
    CMP=lambda a,b,l,e,m:ON(P('compare',a,b),'order',(None,l),(None,e),(None,m))
    EMPTY=lambda t,yes,no:CMP(('length',t),K('zero'),yes,yes,no)
    D={}
    D['norm']=(['p','q'],CMP(V('p'),V('q'),CAS(1,P('sub',V('q'),V('p'))),K('nought'),CAS(0,P('sub',V('p'),V('q')))))
    # p·x − a·y
    def cross(k,p,x,a,y):
        # sums by sign: first product, then second
        def second(P1,Q1):
            t=lambda:P('mul',V('u2'),V('v2'))
            return ON(a,'signed',('u2',ON(y,'signed',('v2',k(P1,P('add',Q1,t()))),('v2',k(P('add',P1,t()),Q1)))),('u2',ON(y,'signed',('v2',k(P('add',P1,t()),Q1)),('v2',k(P1,P('add',Q1,t()))))))
        t=lambda:P('mul',V('u1'),V('v1'))
        return ON(p,'signed',('u1',ON(x,'signed',('v1',second(t(),K('zero'))),('v1',second(K('zero'),t())))),('u1',ON(x,'signed',('v1',second(K('zero'),t())),('v1',second(t(),K('zero'))))))
    D['cross']=(['p','x','a','y'],cross(lambda p,q:C('norm',p,q),V('p'),V('x'),V('a'),V('y')))
    q=lambda:G(P('divmod',V('u'),V('v')),0)
    D['over']=(['s','d'],ON(V('s'),'signed',('u',ON(V('d'),'signed',('v',CAS(0,q())),('v',CAS(1,q())))),('u',ON(V('d'),'signed',('v',CAS(1,q())),('v',CAS(0,q()))))))
    # (p·R − a·Q) / d, field by field
    D['mix']=(['p','R','a','Q','d'],EMPTY(V('R'),K('empty'),T(C('over',C('cross',V('p'),G(V('R'),0),V('a'),G(V('Q'),0)),V('d')),C('mix',V('p'),G(V('R'),1),V('a'),G(V('Q'),1),V('d')))))
    # every row of the chain L with the pivot row
    D['clear']=(['p','Q','L','d'],EMPTY(V('L'),K('empty'),LET('r',G(V('L'),0),T(C('mix',V('p'),G(V('r'),1),G(V('r'),0),V('Q'),V('d')),C('clear',V('p'),V('Q'),G(V('L'),1),V('d'))))))
    # the chain with a row whose first number isn't 0 in front; S holds those passed over
    size=lambda s,z,nz:ON(s,'signed',('w0',CMP(V('w0'),K('zero'),z,z,nz)),('w0',CMP(V('w0'),K('zero'),z,z,nz)))
    D['front']=(['L','S'],EMPTY(V('L'),K('empty'),size(G(G(V('L'),0),0),C('front',G(V('L'),1),T(G(V('L'),0),V('S'))),T(G(V('L'),0),C('back',V('S'),G(V('L'),1))))))
    D['back']=(['S','L'],EMPTY(V('S'),V('L'),C('back',G(V('S'),1),T(G(V('S'),0),V('L')))))
    # elimination and then substitution: gives ⟨d, chain of the numbers w from this unknown on⟩, x = w / d
    D['solve']=(['L','d'],EMPTY(V('L'),T(V('d'),K('empty')),LET('F',C('front',V('L'),K('empty')),EMPTY(V('F'),K('empty'),
        LET('r',G(V('F'),0),LET('p',G(V('r'),0),LET('t',C('solve',C('clear',V('p'),G(V('r'),1),G(V('F'),1),V('d')),V('p')),
            EMPTY(V('t'),K('empty'),T(G(V('t'),0),T(C('over',C('rest',G(V('r'),1),G(V('t'),1),G(V('t'),0),K('zero'),K('zero')),V('p')),G(V('t'),1)))))))))))
    # d·b − a·w − …
    k=lambda p,q:C('norm',p,q)
    t=lambda:P('mul',V('u'),V('v'))
    p_,q_=V('p'),V('q')
    D['rest']=(['R','w','d','p','q'],EMPTY(V('w'),
        ON(G(V('R'),0),'signed',('u',ON(V('d'),'signed',('v',k(P('add',p_,t()),q_)),('v',k(p_,P('add',q_,t()))))),('u',ON(V('d'),'signed',('v',k(p_,P('add',q_,t()))),('v',k(P('add',p_,t()),q_))))),
        ON(G(V('R'),0),'signed',
          ('u',ON(G(V('w'),0),'signed',('v',C('rest',G(V('R'),1),G(V('w'),1),V('d'),p_,P('add',q_,t()))),('v',C('rest',G(V('R'),1),G(V('w'),1),V('d'),P('add',p_,t()),q_)))),
          ('u',ON(G(V('w'),0),'signed',('v',C('rest',G(V('R'),1),G(V('w'),1),V('d'),P('add',p_,t()),q_)),('v',C('rest',G(V('R'),1),G(V('w'),1),V('d'),p_,P('add',q_,t()))))))))
    D['main']=(['L'],C('solve',V('L'),K('unit')))
    pool={'zero':0,'one':1,'empty':['tuple',[]],'nought':['case','signed',2,0,'zero'],'unit':['case','signed',2,0,'one']}
    return {'declarations':[['signed',2]],'builtin_pool':[],'pool':pool,'program':{'entry':'main','definitions':{k:written(k,a,e) for k,(a,e) in D.items()}}}
if __name__=='__main__':
    print(json.dumps(program(),ensure_ascii=False,indent=1))
