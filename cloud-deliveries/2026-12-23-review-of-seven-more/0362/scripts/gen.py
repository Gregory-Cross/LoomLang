"""Reviewer's own program generator (no code of the author's). program(seed) -> (document, family)."""
import random
EDGE=[0,1,2,3,4,7,8,15,16,31,32,63,64,127,128,255,256,511,1023,1024,4095]
COUNT={'c':3,'z':0,'d':2,'option':2,'order':3,'truth':2}
U=('T',)
class G:
    def __init__(g,seed):
        g.r=random.Random(seed); g.pool={}; g.ix={}; g.defs={}; g.n=0; g.decl=[['c',3],['z',0],['d',2]]
        g.ref(U); g.ref(('K','option',0,U)); g.calls=[]
    def ref(g,v):
        if v in g.ix: return g.ix[v]
        if isinstance(v,int): e=v if v<2**53 or g.r.random()<.5 else ['natural',v.bit_length(),bin(v)[:1:-1]]
        elif v[0]=='T': e=['tuple',[g.ref(x) for x in v[1:]]]
        else: e=['case',v[1],COUNT[v[1]],v[2],g.ref(v[3])]
        k='k%d'%len(g.pool); g.pool[k]=e; g.ix[v]=k; return k
    def num(g):
        x=g.r.random()
        if x<.6: return max(0,g.r.choice(EDGE)+g.r.choice([0,0,0,-1,1]))
        if x<.97: return g.r.randrange(1<<g.r.randrange(1,13))
        return g.r.randrange(1<<70)
    def val(g,kind,dep=2):
        r=g.r
        if kind=='any': kind=r.choice(['nat','nat','tup','case'])
        if kind=='nat' or dep<0: return g.num()
        if kind=='tup': return ('T',*[g.val('any',dep-1) for _ in range(r.choice([0,1,1,2,2,3,4,5]))])
        if kind=='chain':
            v=('K','c',0,U)
            for _ in range(r.randrange(0,6)): v=('K','c',1,v)
            return v
        ch=r.choice(['c','c','d','order','option','truth']); return ('K',ch,r.randrange(COUNT[ch]),U if r.random()<.4 else g.val('any',dep-1))
    def site(g,d,node): g.n+=1; o='q%d'%g.n; g.defs[d]['sites'][o]=node; return o
    def lit(g,d,v): return g.site(d,['literal',g.ref(v)])
    # env: list of (binder, kind guess)
    def leaf(g,d,env,kind):
        c=[b for b,k in env if kind in('any',k) or g.r.random()<.12]
        if c and g.r.random()<.75: return g.site(d,['local',g.r.choice(c)])
        return g.lit(d,g.val(kind,1))
    def ex(g,d,env,kind,dep,an=True):
        """an=False: an analysis here is refused by B14 (operand of prim/get/length, looked at through let bodies)."""
        r=g.r
        if r.random()<.10: kind='any'
        if dep<=0: return g.leaf(d,env,kind)
        f=['let']+(['analysis']*2 if an else [])+(['call']*2 if g.calls else [])
        f+={'nat':['add','sub','length','get','add','sub'],'tup':['tuple']*4,'case':['case','case','compare','compare'],'any':['tuple','case','add','sub','compare','length','get'],'chain':['leaf']}[kind]
        f=r.choice(f)
        if f=='leaf': return g.leaf(d,env,kind)
        if f in('add','sub','compare'):
            a=g.ex(d,env,'nat',dep-1,False); b=a if r.random()<.2 else g.ex(d,env,'nat',dep-1,False); return g.site(d,['prim',f,[a,b]])
        if f=='length': return g.site(d,['length',g.ex(d,env,'tup',dep-1,False)])
        if f=='get': return g.site(d,['get',g.ex(d,env,'tup',dep-1,False),g.ex(d,env,'nat',dep-1,False) if r.random()<.4 else g.lit(d,r.randrange(5))])
        if f=='tuple':
            n=r.choice([0,1,2,2,3,4]); xs=[g.ex(d,env,'any',dep-1) for _ in range(n)]
            return g.site(d,['tuple',xs])
        if f=='case':
            ch=r.choice(['c','c','d','option','truth']); return g.site(d,['case',ch,r.randrange(COUNT[ch]),g.ex(d,env,'any',dep-1)])
        if f=='let':
            k2=r.choice(['nat','nat','any','tup','case']); a=g.ex(d,env,k2,dep-1); g.n+=1; o='q%d'%g.n
            g.defs[d]['sites'][o]=None; b=g.ex(d,env+[(d+'.'+o,k2)],kind,dep-1,an); g.defs[d]['sites'][o]=['let',a,b]; return o
        if f=='call':
            t,ks=r.choice(g.calls); return g.site(d,['call',t,[g.ex(d,env,k,dep-1) for k in ks]])
        ch=r.choice(['order','order','c','d','option','z' if r.random()<.3 else 'c'])
        if ch=='order' and r.random()<.8: s=g.site(d,['prim','compare',[g.ex(d,env,'nat',dep-1,False),g.ex(d,env,'nat',dep-2,False)]])
        else: s=g.ex(d,env,'case',dep-1)
        g.n+=1; o='q%d'%g.n; g.defs[d]['sites'][o]=None
        js=list(range(COUNT[ch])); r.shuffle(js)
        full=r.random()<.55; js=js if full else js[:r.randrange(len(js)+1)]
        el=None if len(js)==COUNT[ch] and r.random()<.7 else g.ex(d,env,kind,dep-1)
        arms=[[j,g.ex(d,env+[(f'{d}.{o}.b{i}','any')],kind,dep-1)] for i,j in enumerate(js)]
        g.defs[d]['sites'][o]=['case_of',s,ch,arms,el]; return o
    def pat(g,names,dep,env,pre):
        r=g.r
        if r.random()<.35 or dep==0:
            x='x%d'%len(names); names.append(x); env.append((pre+x,'any')); return ['var',x]
        ch=r.choice(['c','c','d','option']); return ['con',ch,r.randrange(COUNT[ch]),[] if r.random()<.4 else [g.pat(names,dep-1,env,pre)]]
    def rules(g,f,k,dep):
        rs=[]; D=g.defs[f]
        for i in range(g.r.randrange(1,5)):
            nm=[]; env=[]; ps=[g.pat(nm,2,env,f'{f}.r{i}.') for _ in range(k)]
            if g.r.random()<.12: ps=[['var','x%d'%j] for j in range(k)]; env=[(f'{f}.r{i}.x{j}','any') for j in range(k)]
            rs.append({'patterns':ps,'body':g.ex(f,env,'any',dep)})
        D['rules']=rs
    def loop(g,f,mode):
        """structural recursion on a chain c.1(c.1(..c.0())), with an accumulator; tail (jump) or not; last rule may be missing."""
        r=g.r; D=g.defs[f]; P=f+'.r1.'; acc=P+'a'
        base=g.ex(f,[(f+'.r0.a','nat')],'any',1)
        step=r.choice(['add','sub','keep','dbl','tuple'])
        def loc(b): return g.site(f,['local',b])
        if step=='keep': a=loc(acc)
        elif step=='dbl': c=loc(acc); a=g.site(f,['prim','add',[c,c]])
        elif step=='tuple': a=g.site(f,['tuple',[loc(acc) for _ in range(r.randrange(1,3))]])
        else: a=g.site(f,['prim',step,[loc(acc),g.lit(f,r.randrange(9))]])
        x=loc(P+'t'); c=g.site(f,['call',f,[x,a]])
        if mode=='jump-let': g.n+=1; o='q%d'%g.n; D['sites'][o]=['let',g.ex(f,[(acc,'nat')],'nat',1),c]; c=o
        if mode=='nontail': c=r.choice([lambda:g.site(f,['prim',r.choice(['add','sub','compare']),[c,g.lit(f,r.randrange(20))]]),lambda:g.site(f,['tuple',[c]]),lambda:g.site(f,['case','c',1,c]),lambda:g.site(f,['length',c])])()
        rs=[{'patterns':[['con','c',0,[]],['var','a']],'body':base},{'patterns':[['con','c',1,[['var','t']]],['var','a']],'body':c}]
        if r.random()<.25: rs[0]['patterns'][0]=['con','c',2,[]]     # the end of the chain is unmatched, at depth
        elif r.random()<.3: rs.append({'patterns':[['var','u'],['var','v']],'body':g.lit(f,r.randrange(300))})
        D['rules']=rs
    def add(g,f,ps): g.defs[f]={'parameters':ps,'sites':{}}
def program(seed):
    if seed>=200000: return aimed_get(seed)  # seeds from 200000
    if seed>=100000: return aimed(seed)      # seeds from 100000: the aimed family
    g=G(seed); r=g.r; fam=['plain','plain','calls','rules','rules','loop','spin'][r.randrange(7)] if r.random()>.03 else 'descend'
    ik=r.choice(['nat','nat','nat','tup','case','any'])
    if fam=='spin' : fam='calls'
    if fam in('calls','rules'):
        for i in range(r.randrange(1,4)):
            f='f%d'%i; ks=[r.choice(['nat','any','case','tup']) for _ in range(r.randrange(1,4))]; g.add(f,['p%d'%j for j in range(len(ks))])
            if fam=='rules' and (i==0 or r.random()<.6): g.rules(f,len(ks),r.randrange(0,3)); ks=[r.choice(['case','any']) for _ in ks]
            else: g.defs[f]['root']=g.ex(f,[(f'{f}.p{j}',k) for j,k in enumerate(ks)],'any',r.randrange(1,4))
            g.calls.append((f,ks))
    if fam=='loop':
        g.add('f0',['p','a']); g.loop('f0',r.choice(['jump','jump-let','nontail'])); g.calls.append(('f0',['chain','nat'])); 
        if r.random()<.5: ik='chain'
    g.add('main',['p'])
    if fam=='descend':   # n -> n-1 on naturals: a loop the finite table cannot rank
        ik='nat'; g.add('f0',['p']); x=lambda:g.site('f0',['local','f0.p']); s=g.site('f0',['prim','compare',[x(),g.lit('f0',0)]])
        t=g.site('f0',['call','f0',[g.site('f0',['prim','sub',[x(),g.lit('f0',1)]])]]); g.defs['f0']['root']=g.site('f0',['case_of',s,'order',[[1,g.lit('f0',7)]],t])
        inp=r.randrange(40); g.defs['main']['root']=g.site('main',['call','f0',[g.site('main',['local','main.p'])]])
    else:
        inp=g.val(ik,2) if ik!='nat' or r.random()<.2 else (r.randrange(1<<r.randrange(1,12)) if r.random()<.5 else g.num())
        env=[('main.p',ik)]
        if fam=='loop' and ik=='chain':
            c=g.site('main',['call','f0',[g.site('main',['local','main.p']),g.lit('main',g.num())]]); w=r.randrange(8)
            wrap=[None,lambda:['tuple',[c,g.lit('main',5)]],lambda:['case','c',1,c],lambda:['prim','add',[c,g.lit('main',5)]],lambda:['length',c],lambda:['get',c,g.lit('main',0)],lambda:['tuple',[g.lit('main',9),c]],None][w]
            root=c if wrap is None else g.site('main',wrap())
        else: root=g.ex('main',env,'any',r.randrange(1,5))
        g.defs['main']['root']=root
    for f,D in g.defs.items(): assert None not in D['sites'].values()
    doc={'batch':'R0362','start':'s%d'%seed,'context':{'admission':'a','admission_map':'m','build':'none','descriptors':{'canonical':'E3','hash':'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e','profile':'a3b-pair'},'export':'b','program':'p','schedule':'no-external-interruption','scope':'serial-root'},
     'pool':g.pool,'admissions':{'h':g.ref(inp)},'offered':['h'],'grant':{'W':10**7,'C':10**7},'declarations':g.decl,'program':{'entry':'main','definitions':g.defs},'selection':['main','entry',1],'builtin_pool':[g.ref(U),g.ref(('K','option',0,U))]}
    return doc,fam,g
def aimed(seed):
    """Failure on part of the domain only, inside each composite, before dear later work; heads that match on part of the domain only."""
    g=G(seed); r=g.r; p0=r.choice([5,9,12,20,40,100,3]); g.add('f',['x']); g.add('main',['p'])
    L=lambda b,d='main':g.site(d,['local',b]); N=lambda v,d='main':g.lit(d,v); P=lambda:L('main.p')
    k=lambda:max(0,p0+r.randrange(-3,4))
    # a value whose tag or payload depends on p
    def var(depth=1):
        s=g.site('main',['prim','compare',[P(),N(k())]])
        if r.random()<.45: return s
        g.n+=1; o='q%d'%g.n; g.defs['main']['sites'][o]=None
        def one():
            y=r.randrange(4)
            if y==0: return N(('K','c',r.randrange(3),U))
            if y==1: return g.site('main',['case','c',r.randrange(3),P()])
            if y==2 and depth: return g.site('main',['case','c',r.randrange(3),var(0)])
            return N(('K','d',1,('K','c',r.randrange(3),g.num())))
        g.defs['main']['sites'][o]=['case_of',s,'order',[[0,one()],[1,one()],[2,one()]],None]; return o
    rs=[]
    for i in range(r.randrange(1,4)):
        nm=[];en=[]; q=g.pat(nm,2,en,f'f.r{i}.')
        if r.random()<.5: q=['con','order',r.randrange(3),[]]; en=[]
        if q[0]=='var' and i==0: q=['con','order',1,[]]; en=[]
        rs.append({'patterns':[q],'body':g.ex('f',en,'any',r.randrange(0,3))})
    if r.random()<.3: rs.append({'patterns':[['var','x0']],'body':g.lit('f',g.num())})
    g.defs['f']['rules']=rs
    c=lambda:g.site('main',['call','f',[var()]])
    big=lambda:g.site('main',['prim','add',[N(2**r.randrange(3,60)),N(77)]]); w=seed%9; s=lambda n:g.site('main',n)
    def let(a,mk):
        g.n+=1; o='q%d'%g.n; g.defs['main']['sites'][o]=None; g.defs['main']['sites'][o]=['let',a,mk('main.'+o)]; return o
    def an(a):
        g.n+=1; o='q%d'%g.n; g.defs['main']['sites'][o]=None; g.defs['main']['sites'][o]=['case_of',a,r.choice(['c','order','option']),[[0,big()],[1,N(3)]],P()]; return o
    root=[lambda:c(),lambda:s(['tuple',[big(),c(),big()]]),lambda:s(['case','c',1,c()]),lambda:s(['call','g',[big(),c()]]),lambda:s(['prim',r.choice(['add','sub','compare']),[big(),c()] if r.random()<.5 else [c(),big()]]),
          lambda:s(['length',c()]),lambda:s(['get',c(),big()] if r.random()<.5 else ['get',N(('T',1,99)),c()]),lambda:let(c(),lambda b:s(['tuple',[L(b),big()]])),lambda:an(c())][w]
    if w==3: g.add('g',['a','b']); g.defs['g']['root']=g.site('g',['tuple',[g.site('g',['local','g.b']),g.site('g',['local','g.a'])]])
    root=root()
    if r.random()<.3: root=s(['tuple',[root,big()]])
    g.defs['main']['root']=root
    doc,_,_=program(1); doc={**doc,'start':'a%d'%seed,'pool':g.pool,'admissions':{'h':g.ref(p0)},'declarations':g.decl,'program':{'entry':'main','definitions':g.defs},'builtin_pool':[g.ref(U),g.ref(('K','option',0,U))]}
    return doc,'aimed%d'%w,g
def aimed_get(seed):
    """get whose index depends on the input and crosses fields of unequal widths and kinds, and the arity; the result is then priced."""
    g=G(seed); r=g.r; g.add('main',['p']); s=lambda n:g.site('main',n); P=lambda:s(['local','main.p'])
    n=r.randrange(2,9); p0=r.randrange(0,16); fs=[r.choice([g.num(),2**r.randrange(1,40),1,('T',),('K','c',1,300)]) for _ in range(n)]
    ix=r.choice([P,lambda:s(['prim','sub',[P(),g.lit('main',r.randrange(1,9))]])])()
    t=g.lit('main',('T',*fs)) if r.random()<.5 else s(['tuple',[g.lit('main',f) if r.random()<.7 else P() for f in fs]])
    x=s(['get',t,ix]); y=lambda:g.lit('main',g.num())
    g.defs['main']['root']=[lambda:x,lambda:s(['prim',r.choice(['add','sub','compare']),[x,y()]]),lambda:s(['tuple',[x,y()]]),lambda:s(['case','c',1,x]),lambda:s(['length',x]),lambda:s(['get',g.lit('main',('T',5)),x])][seed%6]()
    doc,_,_=program(1); doc={**doc,'start':'g%d'%seed,'pool':g.pool,'admissions':{'h':g.ref(p0)},'declarations':g.decl,'program':{'entry':'main','definitions':g.defs},'builtin_pool':[g.ref(U),g.ref(('K','option',0,U))]}
    return doc,'aimed-get',g
def with_input(g,doc,v):
    d={**doc}; k=g.ref(v); d['pool']=dict(g.pool); d['admissions']={'h':k}; return d
