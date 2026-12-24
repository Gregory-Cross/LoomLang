"""names.py EVALUATOR [N]: N drawn programs for each edition. Q meets every condition of `Alike` (LoomE3/Renamed.lean) in the freest way it allows:
new names for sites, definitions, parameters, variables, pool entries; definitions shuffled, more of them, two equal ones made one; one site used in both places of a `prim`
where P has two equal ones; a choice renamed, also with another number of cases; other declared choices. Compared: answer, both sums paid, end, for a
large allowance, for exactly the price, and for one less of each. Then conditions broken one at a time: must be noticed."""
import itertools
import json,random,subprocess,sys,collections,copy,concurrent.futures as F
EV=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 200
OPS={'a3b-pair':['add','sub','compare'],'a4-pair':['add','sub','compare','mul','divmod','shl','shr','and','or','xor']}
KEY=itertools.count(1000)
CH={'kind':3,'pair':2}
def draw(r,ed):
    """P: list of (name, arity, body or rules); expression as nested lists; locals by ('v', key)."""
    n=r.randint(2,5); ar=[1]+[r.randint(1,3) for _ in range(n-1)]; lit=[0,1,2,5,13,('kind',0,0),('kind',2,('kind',1,4)),('option',1,7),(3,9),()]
    def ex(f,env,d):
        k=r.random()
        if d<=0 or k<.25: return ['local',r.choice(env)] if env and r.random()<.7 else ['lit',r.choice(lit)]
        if k<.5:
            def live():
                while 1:
                    z=ex(f,env,d-1)
                    if z[0] not in('case_of','let'): return z
            op=r.choice(OPS[ed]); a=live(); b=copy.deepcopy(a) if r.random()<.2 else (['lit',r.choice([0,1,2,3])] if op in('shl',) else live())
            return ['prim',op,a,b]
        if k<.58: return ['tuple',[ex(f,env,d-1) for _ in range(r.randint(0,3))]]
        if k<.64: return ['length',ex(f,env,d-1)]
        if k<.70: return ['get',ex(f,env,d-1),['lit',r.choice([0,1])]]
        if k<.77: c,m=r.choice([('kind',3),('option',2),('pair',2)]); return ['case',c,r.randrange(m),ex(f,env,d-1)]
        if k<.84: key=next(KEY); return ['let',key,ex(f,env,d-1),ex(f,env+[('let',key)],d-1)]
        if k<.93:
            c,m=r.choice([('kind',3),('option',2),('order',3)]); arms=[]; key=next(KEY)
            for i,j in enumerate(r.sample(range(m),r.randint(1,m))): arms.append([j,ex(f,env+[('arm',key,i)],d-1)])
            sub=ex(f,env,d-1) if r.random()<.4 else (['prim','compare',ex(f,env,d-2),ex(f,env,d-2)] if c=='order' else ['case',c,r.randrange(m),ex(f,env,d-2)])
            return ['case_of',key,sub,c,arms,ex(f,env,d-1) if r.random()<.6 or len(arms)<m else None]
        g=r.randrange(n) if r.random()<.15 else r.randrange(f,n)
        if g==0: g=n-1
        return ['call',g,[ex(f,env,d-1) for _ in range(ar[g])]]
    defs=[]
    for f in range(n):
        if f and r.random()<.35:
            rules=[]
            for i in range(r.randint(1,2)):
                ps=[r.choice([['var'],['con','kind',r.randrange(3),['var']],['con','option',0,None],['con','pair',1,['var']]]) for _ in range(ar[f])]
                vs=[('rv',i,j) for j,p in enumerate(ps) if p[0]=='var' or p[-1]]; rules.append([ps,ex(f,vs,2)])
            rules.append([[['var']]*ar[f],ex(f,[('rv',len(rules),j) for j in range(ar[f])],2)]) if r.random()<.8 else 0
            defs.append([ar[f],'rules',rules])
        else: defs.append([ar[f],'plain',ex(f,[('par',i) for i in range(ar[f])],3 if f else 4)])
    if n>2 and r.random()<.3: defs.append(copy.deepcopy(defs[-1])); ar.append(ar[-1])         # two equal ones; keys of lets are the same objects' copies
    return defs,r.choice(lit+[8,(1,(2,3)),('pair',1,5)])
def write(defs,x,ed,r,plain,choice=None,broken=None):
    """A start document. plain: names in order; else names drawn, definitions shuffled, more of them."""
    ch=lambda c:(choice or {}).get(c,(c,{**CH,'option':2,'order':3}[c]))
    n=len(defs); used=set()
    def new(h):
        while 1:
            s=h if plain else ''.join(r.choice('abcxyz_QZ09') for _ in range(r.randint(1,9)))
            if plain: s=h+str(len(used))
            if s[0].isalpha() and s not in used and s not in('entry','main') : used.add(s); return s
    target=list(range(n))
    if not plain:
        keep={}
        for i,d in enumerate(defs):
            k=repr_(d)
            if i and k in keep: target[i]=keep[k]
            elif i: keep[k]=i
    dn=[new('f') for _ in defs]; pool={}; plabel={}
    def val(v):
        if isinstance(v,int): e=v
        elif len(v)==3 and isinstance(v[0],str): c,m=ch(v[0]); e=['case',c,m,v[1],val(v[2])]
        else: e=['tuple',[val(z) for z in v]]
        j=json.dumps(e)
        if j not in plabel: plabel[j]=new('p'); pool[plabel[j]]=e
        return plabel[j]
    out={}
    def definition(i,name):
        a,kind,body=defs[i]; local=set(); sites={}
        def site(e):
            while 1:
                s=('s%d'%len(sites)) if plain else ''.join(r.choice('abcde19_') for _ in range(r.randint(1,7)))
                if s[0].isalpha() and s not in local and s!='entry': break
            local.add(s); sites[s]=None; sites[s]=e(s) if callable(e) else e; return s
        params=[('x%d'%i) if plain else 'P'+str(r.randrange(10**6))+'q%d'%i for i in range(a)]; where={}
        def go(e):
            t=e[0]
            if t=='local':
                k=e[1]; return site(['local',name+'.'+(params[k[1]] if k[0]=='par' else f'r{k[1]}.v{k[2]}' if k[0]=='rv' else where[k[1]] if k[0]=='let' else f'{where[k[1]]}.b{k[2]}')])
            if t=='lit': return site(['literal',val(e[1])])
            if t=='prim':
                if not plain and repr_(e[2])==repr_(e[3]) and broken is None and flat(e[2]): s=go(e[2]); return site(['prim',e[1],[s,s]])
                a,b=go(e[2]),go(e[3]); return site(['prim',e[1],[b,a] if broken=='operands' and e[1]=='sub' else [a,b]])
            if t=='tuple': return site(['tuple',[go(z) for z in e[1]]])
            if t in('length',): return site(['length',go(e[1])])
            if t=='get': return site(['get',go(e[1]),go(e[2])])
            if t=='case': return site(['case',ch(e[1])[0],e[2],go(e[3])])
            if t=='let':
                def f(s): where[e[1]]=s; return ['let',go(e[2]),go(e[3])]
                return site(f)
            if t=='case_of':
                def f(s): where[e[1]]=s; return ['case_of',go(e[2]),ch(e[3])[0],[[j,go(b)] for j,b in e[4]],go(e[5]) if e[5] else None]
                return site(f)
            if t=='call': return site(['call',dn[target[e[1]]],[go(z) for z in e[2]]])
        if kind=='plain': return {'parameters':params,'root':go(body),'sites':sites}
        def pat(p,j): return ['var','v%d'%j] if p[0]=='var' else ['con',ch(p[1])[0],p[2],[pat(p[3],j)] if p[3] else []]
        rules=[{'patterns':[pat(p,j) for j,p in enumerate(ps)],'body':go(b)} for ps,b in body]
        return {'parameters':params,'rules':rules,'sites':sites}
    order=[i for i in range(n) if target[i]==i]
    for i in order: out[dn[i]]=definition(i,dn[i])
    if not plain:
        for _ in range(r.randint(1,3)): z=new('g'); out[z]={'parameters':['u','w'],'root':'t','sites':{'t':['call',dn[0],['l']],'l':['local',z+'.w']}}
        it=list(out.items()); r.shuffle(it); out=dict(it)
    decl=[list(ch(c)) for c in CH]+([] if plain else [['more',4]])
    return {'batch':'m','start':'s','context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':ed},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},
      'admissions':{'input':val(x)},'pool':pool,'offered':['input'],'grant':{'W':4000,'C':1500},'declarations':decl,'program':{'entry':dn[0],'definitions':out},'selection':[dn[0],'entry',1],'builtin_pool':[]}
def repr_(e):
    names={}
    def g(z):
        if isinstance(z,(list,tuple)): return '('+','.join(map(g,z))+')'
        return repr(z) if isinstance(z,(int,str,type(None))) else names.setdefault(id(z),f'K{len(names)}')
    return g(e)
def flat(e): return e[0] in('local','lit') or e[0]=='prim' and flat(e[2]) and flat(e[3])
def run(d,g=None):
    if g: d={**d,'grant':{'W':g[0],'C':g[1]}}
    b=json.dumps(d).encode(); p=subprocess.run([EV,'m/s','ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=10)
    if p.returncode or b'"projection"' not in p.stdout: return ('refused',(p.stderr+p.stdout).decode()[-160:]),(0,0)
    L=p.stdout.splitlines(); paid=(0,0)
    for l in reversed(L[:-1]):
        e=json.loads(l)
        if e.get('committed_pair'): paid=tuple(e['committed_pair']); break
    z=json.loads(L[-1]).get('projection'); return (z.get('result'),json.dumps(z.get('stop')) if 'stop' in z else 'failure' if 'failure' in z else 'result' if 'result' in z else str(z)[:80]),paid
def back(res,choice):
    s=res[0][0]
    if isinstance(s,str) and choice:
        import re; m={b:a for a,(b,_) in choice.items()}; s=re.sub(r'\b(\w+)\.(?=\d)',lambda z:m.get(z[1],z[1])+'.',s)
    return ((s,res[0][1]),res[1])
def one(t):
    try: return one_(t)
    except subprocess.TimeoutExpired: return 'over 10 s, not compared',None
def one_(t):
    ed,seed,broken=t; r=random.Random(f'{ed}{seed}'); seen=None
    while seen!=1:
        defs,x=draw(r,ed); P=write(defs,x,ed,r,True); a=run(P); seen=a[0][0]!='refused' or 0; seen=int(seen)
    choice={'kind':('sort_of',r.choice([3,5])),'pair':('kind',2)} if r.random()<.5 else None
    a=run(P); out=[]
    if a[0][0]=='refused': return 'P refused',a[0][1]
    Q=write(defs,x,ed,r,False,choice,broken)
    if broken=='number':
        k=next(k for k,v in Q['pool'].items() if isinstance(v,int)); Q['pool'][k]=10**6+7
    grants=[None]
    if a[0][1]=='result': W,C=a[1]; grants+=[(W,C),(W-1,C)]+([(W,C-1)] if C else [])
    for g in grants:
        p,q=run(P,g),back(run(Q,g),choice)
        if q[0][0]=='refused': return 'Q refused',q[0][1]
        if p!=q: return 'DIFFERENT',(seed,g,p,q)
        out.append(p[0][1])
    return 'same: '+a[0][1][:30],None
if __name__=='__main__':
    for ed in sys.argv[3:] or OPS:
        for broken in (None,'operands','number'):
            m=N if broken is None else 60; c=collections.Counter(); ex=[]
            with F.ThreadPoolExecutor(2) as pool:
                for k,w in pool.map(one,[(ed,s,broken) for s in range(m)]):
                    c[k]+=1
                    if w and len(ex)<6: ex.append((k,w))
            print(ed,'broken: '+broken if broken else 'all conditions met',dict(c)); print('   ',ex) if ex else 0
