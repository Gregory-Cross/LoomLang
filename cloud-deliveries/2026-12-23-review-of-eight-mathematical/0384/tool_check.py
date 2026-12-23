"""Tests suggest.py.   python3 tool_check.py AUTHOR_FOLDER random COUNT SEED N [--plant]     random programs, N of them also in the reference
                       python3 tool_check.py AUTHOR_FOLDER files FILE...                 start documents (any JSON with program and pool)
For every suggestion: applied alone by my own code; value, admission, and the price difference against
(stated saving) x (reaches of the site, counted by an extra read). For the emitted document: the sum over what it applied."""
from tree import *
import json, random, copy, importlib.util, pathlib
from collections import Counter
sp=importlib.util.spec_from_file_location('suggest',pathlib.Path(sys.argv[1])/'suggest.py'); T=importlib.util.module_from_spec(sp); sp.loader.exec_module(T)
CAP=2*10**5     # bound on work; a run that reaches it is counted as capped
def ch(e): return {'call':lambda:e[2],'prim':lambda:e[2],'tuple':lambda:e[1],'case':lambda:[e[3]],'length':lambda:[e[1]],'get':lambda:e[1:],'let':lambda:e[1:],
    'case_of':lambda:[e[1]]+[b for _,b in e[3]]+([e[4]] if e[4] is not None else [])}.get(e[0],lambda:[])()
def drop(S,s): 
    for c in dict.fromkeys(ch(S[s])): drop(S,c)
    del S[s]
def b14(g):
    live=[g['entry']]
    for d in live: live+=[f for f in dict.fromkeys(e[1] for e in g['definitions'][d]['sites'].values() if e[0]=='call') if f not in live]
    for D in map(g['definitions'].get,live):
        S=D['sites']
        for e in S.values():
            for c in {'prim':lambda:e[2],'length':lambda:[e[1]],'get':lambda:e[1:]}.get(e[0],lambda:[])():
                while S[c][0]=='let': c=S[c][2]
                if S[c][0]=='case_of': return True
    return False
def apply(g,q):
    """my own application of one suggestion"""
    g=copy.deepcopy(g); d,s=q['def'],q['site']; S=g['definitions'][d]['sites']; e=S[s]; ren=[]
    if q['rule']==1:
        S[s]=S.pop(e[1]); del S[e[2]]; old=f"{d}.{e[1]}"; new=f"{d}.{s}"
        for x in S.values():
            if x[0]=='local' and (x[1]==old or x[1].startswith(old+'.b') and x[1][len(old)+2:].isdigit()): x[1]=new+x[1][len(old):]
    elif q['rule']==3:
        y=S.pop(e[1]); S[s]=S.pop(e[2]); old=f"{d}.{e[2]}"; new=f"{d}.{s}"
        for x in S.values():
            if x[0]=='local' and x[1]==new: x[:]=y
        for x in S.values():
            if x[0]=='local' and (x[1]==old or x[1].startswith(old+'.b') and x[1][len(old)+2:].isdigit()): x[1]=new+x[1][len(old):]
    else:
        f=g['definitions'][e[1]]; ar=dict(zip([e[1]+'.'+p for p in f['parameters']],[S[t] for t in e[2]])); n=[0]
        for t in e[2]: del S[t]
        def put(t,at=None):
            if at is None:
                while f"my{n[0]}" in S: n[0]+=1
                at=f"my{n[0]}"; S[at]=0
            x=f['sites'][t]; S[at]=copy.deepcopy(ar[x[1]]) if x[0]=='local' else T.mapkids(x,put); return at
        put(f['root'],s)
    return g
def reaches(g,q,v,L0,base):
    g=copy.deepcopy(g); S=g['definitions'][q['def']]['sites']; e=S[q['site']]; at={1:lambda:e[2],3:lambda:e[1],8:lambda:q['site']}[q['rule']]()
    S['wrapped']=S[at]; S['extra']=['literal',next(iter(L0))]; S[at]=['let','extra','wrapped']
    return go(g,v,L0)[2]-base[2]
def go(g,v,L0):
    P=Prog(g['definitions'],g['entry']); P.L.update(L0)
    try: return P.run(v,CAP,None)
    except RecursionError: return ('stop-work',None,0,0,0)     # helpers that call each other without end
c=Counter(); shown=Counter()
def note(k,d,extra=''):
    c[k]+=1
    if k.startswith('!') and shown[k]<2: shown[k]+=1; print('   ',k,extra,json.dumps(d,ensure_ascii=False)[:300])
def check(doc,v,L0,ref,name=''):
    g=doc['program']; a=go(g,v,L0)
    if a[0]=='stop-work': note('old run capped',0); return
    c['old '+a[0]]+=1; ls=T.suggestions(g); out={}
    for q in ls:
        if q['rule']==8 and ('C' not in q or q['C']): note('!C',q)
        n=apply(g,q); k=reaches(g,q,v,L0,a); c[f"rule {q['rule']} suggested"]+=1; c[f"rule {q['rule']} suggested, reached {'never' if k==0 else 'once' if k==1 else 'more'}"]+=1; out[q['def'],q['site']]=k
        if b14(n):
            note(f"! rule {q['rule']}: the changed program is refused (B14)",g if ref else 0)
            if ref: d2={**doc,'program':n}; z=native(d2); assert z[0]=='refused' and native(doc)[0]!='refused',z; c['that refusal seen in the reference']+=1
            continue
        b=go(n,v,L0)
        if a[:2]!=b[:2]: note('! value differs',{'program':g,'q':q,'v':show(v)}); continue
        if (a[2]-b[2],a[3]-b[3])!=(k*q['W'],0): note('! saving differs',{'q':q,'k':k,'a':a[2:4],'b':b[2:4]})
        else: c[f"rule {q['rule']}: value same, saving as stated times reaches"]+=1
    new,l2,kept=T.rewrite(g)
    if PLANT and kept: new['definitions'][kept[0]['def']]['sites'][kept[0]['site']]=['literal',next(iter(L0))]
    want=sum(q['W']*out[q['def'],q['site']] for q in kept); b=go(new,v,L0)
    if not kept: c['emitted: nothing applied']+=1; return a,a,0,0
    ok=a[:2]==b[:2] and (a[2]-b[2],a[3]-b[3])==(want,0); note('emitted: value and saving right' if ok else '! emitted: wrong',{'p':g,'n':new} if not ok else 0)
    if ref:
        x,y=native(doc),native({**doc,'program':new})
        if x[0]=='refused': note('emitted: the reference refuses the start itself, and the new one '+('too' if y[0]=='refused' else 'not'),0); return a,b,len(kept),want
        good=[x[2:4],y[2:4]]==[a[2:4],b[2:4]] and x[0]==a[0] and y[0]==b[0] and (x[1]==y[1] or x[0]=='failure')
        note('emitted: reference agrees' if good else '! emitted: reference differs',{'x':x,'y':y,'a':a[2:4],'b':b[2:4],'d':new})
    return a,b,len(kept),want
PLANT='--plant' in sys.argv; av=[x for x in sys.argv if x!='--plant']
if av[2]=='files':
    bad=0
    for f in av[3:]:
        try: d=json.loads(open(f).read())
        except Exception: continue
        d=d.get('start_document',d) if type(d) is dict else {}
        if set(d)=={'program','pool','builtin_pool','declarations'}:     # a template without an input: run on the empty tuple
            c['templates, run on the empty tuple']+=1; t=start(d['program'],d['pool'],d['declarations'],(),1,1); t['builtin_pool']=d['builtin_pool']; d=t
        if not('program' in d and 'pool' in d and 'admissions' in d): c['not a start']+=1; continue
        P,v,_,_=from_doc(d); d['grant']={'W':10**9,'C':10**9}; r=check(d,v,dict(P.L),True)
        if r: print(pathlib.Path(f).name,'old',r[0][2:4],'new',r[1][2:4],'applied',r[2],'forecast',r[3],flush=True)
else:
    R=random.Random(int(av[4])); N=int(av[3]); nn=int(av[5])
    for i in range(N):
        A_={'s1':1,'s2':2,'s3':3}; H=dict(HELP)
        def spice(a,env,z=0):
            a=mapk(a,lambda x:x) ; 
            if a[0]=='let': a=('let',a[1],spice(a[2],env),spice(a[3],env+[a[1]]))
            elif a[0]=='case_of': a=('case_of',spice(a[1],env),a[2],[(t,x,spice(b,env+[x])) for t,x,b in a[3]],None if a[4] is None else spice(a[4],env))
            else: a=mapk(a,lambda x:spice(x,env))
            at=lambda:X(R.choice(env)) if env and R.random()<.7 else L(R.choice(LITS)); u=R.random()
            if u<.06: x=fresh(); return ('let',x,a,X(x))
            if u<.12: x=fresh(); return ('let',x,at(),a)
            if u<.3 and a[0] in('local','lit','prim'): f=R.choice(HS); return ('call',f,[at() for _ in range(A_[f])]) if HS else a
            if a[0]=='prim' and u<.4: return ('twice',a[1],a[2])
            if a[0]=='prim' and u<.47: x=fresh(); return ('prim',a[1],a[2],('let',x,('case_of',at(),'order',[(1,fresh(),L(1))],L(2)),X(x)))
            return a
        HS=[]
        for f in('s1','s2','s3'):
            ps=[fresh('q') for _ in range(A_[f])]; HS0=HS; b=spice(gen(R,ps,R.randint(0,2),False,True),ps) if HS else gen(R,ps,R.randint(0,2),False,True); H[f]={'params':ps,'root':b}; HS=HS0+[f]
        b=spice(gen(R,['x'],3,False,R.random()<.8),['x'])
        H['m']={'params':['x'],'root':b}
        y=fresh('q'); H['open']={'params':['a'],'rules':[([['con','option',1,[['var','v']]]],['v'],spice(X('v'),['v'])),([['var','w']],['w'],spice(('tuple',[X('w')]),['w']))]}
        H['down']={'params':['n','s'],'root':('case_of',('prim','compare',X('n'),L(0)),'order',[(2,fresh(),('call','down',[('prim','sub',X('n'),L(2**69)),spice(('prim','add',X('s'),L(1)),['s','n'])]))],X('s'))}
        v=value(R); d=doc(H,v); p,pool=program(H)
        if b14(p): c['start itself refused']+=1; continue
        check(d,v,{k:x for x,k in pool.back.items()},i<nn)
for k,v in sorted(c.items()): print(f"{v:7d}  {k}")
