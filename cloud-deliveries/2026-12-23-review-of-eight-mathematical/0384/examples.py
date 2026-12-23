"""Hand-made programs: the breaking examples of TABLE.md, the ten counterexamples, the numbers of BORDERS.md, the edges of the tool.
python3 examples.py AUTHOR_FOLDER [--plant].  Every line is run in the reference evaluator and compared with the reviewer's evaluator."""
from tree import *
import copy, json, importlib.util, pathlib
sp=importlib.util.spec_from_file_location('suggest',pathlib.Path(sys.argv[1])/'suggest.py'); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
x=X('x'); P=lambda o,a,b:('prim',o,a,b); cmp=lambda a,b:P('compare',a,b); Tu=lambda *a:('tuple',list(a)); let=lambda n,a,b:('let',n,a,b); call=lambda f,*a:('call',f,list(a))
CO=lambda s,c,br,e=None:('case_of',s,c,[(t,fresh(),b) if len(z)==0 else (t,z[0],b) for t,b,*z in br],e)
bad=[0]; seen=[0]
def show1(z): return f"{z[0]} {z[1] if z[0]=='result' else ''} {z[2]}/{z[3]}" if z[2] is not None and z[0] not in('refused','pre-entry') else f"{z[0]}: {str(z[1])[:110]}"
def side(root,v,W=10**6,C=10**6,**D):
    d={'m':{'params':['x'],'root':root}}; d.update(D); used=set()
    for D_ in d.values():
        def walk(a):
            if a[0]=='call': used.add(a[1])
            for k in kids(a): walk(k)
        for z in ([D_['root']] if 'root' in D_ else [q[2] for q in D_['rules']]): walk(z)
    for u in used: 
        if u not in d: d[u]=HELP[u]
    z=nat(d,v,W,C); seen[0]+=1
    if z[0] in('refused','pre-entry'): return z
    y=run(d,v,W,C)
    if z[0] not in('refused','pre-entry') and (z[0],z[2],z[3])!=(y[0],y[2],y[3]): bad[0]+=1; print('  EVALUATORS DIFFER',z,y[:4])
    return z
def pair(title,old,new,v=0,want=None,row=None,W=10**6,C=10**6,**D):
    """want = the expected (value old, value new, dW, dC); row = what the row's formula says"""
    a=side(old,v,W,C,**D); b=side(new,v,W,C,**D); g=(a[2]-b[2],a[3]-b[3]) if a[0]==b[0]=='result' else None
    got=(a[1] if a[0]=='result' else a[0],b[1] if b[0]=='result' else b[0])+(g or ())
    if '--plant' in sys.argv and title.startswith('#28'): want=want[:2]+(want[2]+1,)+want[3:]
    ok=want is None or tuple(want)==got
    if not ok: bad[0]+=1
    print(f"{'ok ' if ok else 'BAD'} {title} | x={show(v)} | old {show1(a)} | new {show1(b)} | saving {g}"+(f" | the row says {row}" if row else ''))
N='option.0(⟨⟩)'; one=lambda s:CO(s,'order',[(1,L(1))],L(0))
print('-- rows')
c3=lambda f:Tu(one(f()),one(f()),one(f()))
pair('#23 x a tuple',c3(lambda:cmp(x,L(0))),let('o',cmp(x,L(0)),c3(lambda:X('o'))),(),(f'⟨{N},{N},{N}⟩',)*2+(7,0),(2*(2+24)-3,4))
pair('#23 x a number',c3(lambda:cmp(x,L(0))),let('o',cmp(x,L(0)),c3(lambda:X('o'))),0,('⟨1,1,1⟩',)*2+(49,4),(49,4))
def loops(e,k,arg=x,bind=False):
    """usual loop: at n = 0 give s, else add e(a) to s. e costs the same at each turn"""
    b=lambda f,extra,q:CO(cmp(X('n'),L(0)),'order',[(1,X('s'))],call(f,P('sub',X('n'),L(1)),X('a'),*extra,P('add',X('s'),q)))
    D=dict(l={'params':['n','a','s'],'root':b('l',[],e)},lc={'params':['n','a','c','s'],'root':b('lc',[X('c')],X('c'))})
    new=let('a',arg,call('lc',L(k),X('a'),rename(e),L(0))) if bind else call('lc',L(k),arg,subst(e,'a',arg),L(0))
    return call('l',L(k),arg,L(0)),new,D
sm=('get',Tu(X('a')),L(0))     # the value of a, price 1+3+1+3 = 8 / 2 at a = 0
for k,row in ((1,(-1,0)),(2,(8-3,2)),(3,(16-5,4))): o,n,D=loops(sm,k); pair(f'#30 usual loop, {k} turns',o,n,0,('0','0',row[0]-1,row[1]),row,**D)
two=call('w',X('a')); D2={'w':{'params':['q'],'root':let('z',X('q'),X('q'))}}   # 1+1+1+1 = 4 / 0
o,n,D=loops(two,2); pair('#30 usual loop, 2 turns, e costs 4: no saving',o,n,0,('0','0',0,0),(1,0),**D,**D2)
o,n,D=loops(sm,2,P('add',x,L(0)),True); pair('#30 usual loop, 2 turns, argument add(x,0) bound first',o,n,0,('0','0',3,2),(5,2),**D)

f={'f':{'params':['p'],'root':CO(L(Case('option',0,())),'option',[(1,X('p'))],L(5))}}
pair('#7 read on a branch not taken',call('f',cmp(x,L(0))),CO(L(NONE),'option',[(1,cmp(x,L(0)))],L(5)),0,('5','5',27,2),(2,0),**f)
pair('#7 one written read, both operands',call('f',P('add',x,L(0))),('twice','add',P('add',x,L(0))),0,('0','0',3-26,-1),(2,0),f={'params':['p'],'root':('twice','add',X('p'))})
g=lambda r:CO(L(NONE),'option',[(1,r)],L(5))
pair('#29 the read on a branch not taken',call('f',Tu(x)),call('g',x),0,('5','5',3,2),(3+1+3,2),f={'params':['t'],'root':g(('get',X('t'),L(0)))},g={'params':['a'],'root':g(X('a'))})
pair('#29 f itself changed, a second caller left: refused',Tu(call('f',Tu(x,x)),call('f',Tu(x))),Tu(call('g',x,x),call('g',Tu(x))),0,('⟨0,0⟩','refused'),None,f={'params':['t'],'root':('get',X('t'),L(0))},g={'params':['a','b'],'root':X('a')})
c0=lambda:cmp(L(0),L(0))
pair('#29 one written read, both operands',call('f',Tu(x)),call('g',x),0,('0','0',11,2),(7,2),f={'params':['t'],'root':('twice','add',('get',X('t'),L(0)))},g={'params':['a'],'root':('twice','add',X('a'))})
pair('#24 subject of another choice: no arm runs',CO(x,'option',[(0,one(c0())),(1,one(c0()))]),let('o',c0(),CO(x,'option',[(0,one(X('o'))),(1,one(X('o')))])),0,(N,N,-26,-2),(-1,0))
an=CO(x,'option',[(1,L(1))],L(2)); sm1=lambda a:P('add',a,L(1))
pair('#1 inside an operand',sm1(let('o',an,X('o'))),sm1(an),NONE,('3','refused'),(1,0))
pair('#4 inside an operand',sm1(call('id',an)),sm1(an),NONE,('3','refused'),(2,0),id={'params':['a'],'root':X('a')})
pair('#6 inside an operand',sm1(call('c',x)),sm1(let('p',x,CO(X('p'),'option',[(1,L(1))],L(2)))),NONE,('3','refused'),(1,0),c={'params':['p'],'root':CO(X('p'),'option',[(1,L(1))],L(2))})
pair('#26 inside an operand',sm1(('get',Tu(an),L(0))),sm1(an),NONE,('3','refused'),None)
pair('#8 less work, more construction',call('f',Tu()),Tu(Tu(),Tu()),0,('⟨⟨⟩,⟨⟩⟩',)*2+(2,-1),(2,-1),f={'params':['p'],'root':Tu(X('p'),X('p'))})
pair('#8 k = 0',call('f',cmp(x,L(0))),L(5),0,('5','5',27,2),(27,2),f={'params':['p'],'root':L(5)})
pair('#2 e fails',let('o',call('only1',L(0)),L(0)),L(0),0,('failure','0'))
pair('#15 x fails',P('sub',L(0),call('only1',L(0))),L(0),0,('failure','0'))
pair('#25 a field fails',('length',Tu(call('only1',L(0)))),L(1),0,('failure','1'))
pair('#28 payload never read',CO(('case','option',1,x),'option',[(1,L(5))],L(0)),let('p',x,L(5)),7,('5','5',5,2),(5,2))
pair('#28 payload read twice',CO(('case','option',1,x),'option',[(1,Tu(X('p'),X('p')),'p')],L(0)),let('p',x,Tu(X('p'),X('p'))),7,('⟨7,7⟩','⟨7,7⟩',5,2),(5,2))
print('-- widths: less work and more construction in #18 and #19')
def A(a,b): return a+b+3*(max(a,b)+1)+4*bits(2*(a+b+2))
def Su(a,b): return 2*a+b+2*(max(a,b)+1)+4*bits(2*(a+b+2))
best={}
for s in range(0,300):
    for a in range(s+1):
        for b_ in range(s-a+1):
            c=s-a-b_; B_=bits
            d18=(Su(B_(a),B_(b_))+Su(B_(max(a-b_,0)),B_(c))-A(B_(b_),B_(c))-Su(B_(a),B_(b_+c)),B_(max(a-b_,0))-B_(b_+c))
            d19=(A(B_(a),B_(b_))+A(B_(a+b_),B_(c))-A(B_(b_),B_(c))-A(B_(a),B_(b_+c)),B_(a+b_)-B_(b_+c))
            for n,d in ((18,d18),(19,d19)):
                k='W+C-' if d[0]>0>d[1] else 'W-C+' if d[0]<0<d[1] else 'W+' if d[0]>0 else None
                if k: best.setdefault((n,k),((a,b_,c),d))
print('smallest sum x+y+z up to 299:',best)
n=0; W=61
for a in range(1,W):
    for b_ in range(1,W):
        for c in range(1,W):
            for s in {max(a,b_),max(a,b_)+1}:
                for t in {max(b_,c),max(b_,c)+1}:
                    n+=1
                    if s<t and A(a,b_)+A(s,c)-A(b_,c)-A(a,t)>0: print('#19 less work, more construction at widths',a,b_,c,s,t); bad[0]+=1
print('#19, all widths up to',W-1,':',n,'cases, none with less work and more construction')
su=lambda a,b:P('sub',a,b); ad=lambda a,b:P('add',a,b)
for (n,k),((a,b_,c),d) in best.items():
    if n==18: pair(f'#18 {k} {a},{b_},{c}',su(su(L(a),L(b_)),L(c)),su(L(a),ad(L(b_),L(c))),0,(str(max(a-b_-c,0)),)*2+d,d)
    else: pair(f'#19 {k} {a},{b_},{c}',ad(ad(L(a),L(b_)),L(c)),ad(L(a),ad(L(b_),L(c))),0,(str(a+b_+c),)*2+d,d)
pair('#18 8,2,6 under the old price as grant',su(su(L(8),L(2)),L(6)),su(L(8),ad(L(2),L(6))),0,('0','stop-construction'),W=81,C=4)
print('-- the ten counterexamples')
pair('1 unused, never ends (W=1000)',let('o',call('spin',x),L(0)),L(0),0,('stop-work','0'),W=1000)
pair('2 add(x,0)',ad(x,L(0)),x,(),(N,'⟨⟩',4,0)); pair('3 sub(x,x)',su(x,x),L(0),(),(N,'0',4,0))
pair('4 add(sub(x,1),1)',ad(su(x,L(1)),L(1)),x,0,('1','0',49,2)); pair('5 compare(x,x)',cmp(x,x),L(ORD(1)),(),(N,'order.1(⟨⟩)',4,0))
pair('6 get(tuple(0,1),1) -> first',('get',Tu(L(0),L(1)),L(1)),L(0),0,('1','0',10,3))
pair('7 hoisted out of two arms',CO(x,'option',[(0,c0()),(1,c0())]),let('o',c0(),CO(x,'option',[(0,X('o')),(1,X('o'))])),NONE,('order.1(⟨⟩)','order.1(⟨⟩)',-1,0))
pair('7 the same under the old price as grant',CO(x,'option',[(0,c0()),(1,c0())]),let('o',c0(),CO(x,'option',[(0,X('o')),(1,X('o'))])),NONE,('order.1(⟨⟩)','stop-work'),W=28,C=2)
pair('8 field 0 never ends (W=1000)',('get',Tu(call('spin',x),L(1)),L(1)),L(1),0,('stop-work','1'),W=1000)
h1=CO(X('p'),'option',[(0,L(0)),(1,L(1))]); pair('9 analysis put into an operand',ad(call('c',x),L(0)),ad(CO(x,'option',[(0,L(0)),(1,L(1))]),L(0)),Case('option',1,()),('1','refused'),c={'params':['p'],'root':h1})
lp=lambda f,e,extra:let('e',e,CO(cmp(X('n'),L(0)),'order',[(1,X('e'))],call(f,su(X('n'),L(1)),*extra)))
pair('10 e = n+1 carried',call('l',L(2)),call('lc',L(2),L(3)),0,('1','3',76,5),l={'params':['n'],'root':lp('l',ad(X('n'),L(1)),[])},lc={'params':['n','c'],'root':lp('lc',X('c'),[X('c')])})
print('-- BORDERS.md')
pair('let x=0 in x',let('o',L(0),X('o')),L(0),0,('0','0',1,0)); pair('the same with W=2',let('o',L(0),X('o')),L(0),0,('stop-work','0'),W=2,C=0)
pair('#19 1,1,0',ad(ad(L(1),L(1)),L(0)),ad(L(1),ad(L(1),L(0))),0,('2','2',4,1),(4,1)); pair('#18 0,0,0',su(su(L(0),L(0)),L(0)),su(L(0),ad(L(0),L(0))),0,('0','0',-1,0),(-1,0))
print('A(1,1), A(2,1), S(1,1) =',A(1,1),A(2,1),Su(1,1),'(said: 24, 28, 23)')
for w,e in ((1,x),(2,let('z',L(0),x)),(3,call('id',x))): pair(f'e of price {w} used twice, shared',Tu(e,rename(e)),let('o',e,Tu(X('o'),X('o'))),0,('⟨0,0⟩','⟨0,0⟩',w-2,0),(w-2,0),id={'params':['a'],'root':X('a')})
print('-- the tool: --emit gives a document that is refused')
def tool(title,d,obs='ordinary',want=None):
    n=copy.deepcopy(d); n['program'],ls,kept=T.rewrite(d['program']); a,b=native(d,observer=obs),native(n,observer=obs); ok=(a[0],b[0])==want
    if not ok: bad[0]+=1
    print(f"{'ok ' if ok else 'BAD'} {title}: applied {len(kept)} | old {show1(a)[:160]} | new {show1(b)[:260]}")
hd={'inc':HELP['inc']}
D={'m':{'params':['x'],'root':call('inc',x)},**hd}; d=doc(D,0); s=json.dumps(d); R=('result','refused')
tool('plain',d,want=('result','result'))
d2=json.loads(s); q=d2['program']['definitions']['m']; q['parameters']=['dot384_s0_1']; q['sites']['s1'][1]='m.dot384_s0_1'; tool('a parameter named dot384_s0_1',d2,want=R)
d3=json.loads(s); d3['selection']=['m','s1',1]; tool('selection names the read that is taken away, report linked-exact',d3,'linked-exact',('result','pre-entry'))
d3=json.loads(s); d3['selection']=['m','s1',1]; tool('the same, ordinary report',d3,'ordinary',('result','result'))
v=0
for _ in range(15): v=(v,v)
D={'m':{'params':['x'],'root':call('big',x)},'big':{'params':['a'],'root':Tu(X('a'),L(v))}}; tool('literal with 65535 paths in the helper',doc(D,0),want=R)
print(f"{seen[0]} runs, {bad[0]} not as expected"); sys.exit(bad[0]>0)
