"""Read exact program09 graph; produce Lean literal and independent source fault controls."""
import hashlib,json,pathlib,sys,copy,itertools
raw=pathlib.Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='1be2d86c3b92b0f43b69939c2abd30b6798ddbff6930560efc52a59d43845250'
d=json.loads(raw); defs=d['program']['definitions']; names=list(defs)
def quote(x):return json.dumps(x,ensure_ascii=True)
def seq(xs):return '['+', '.join(xs)+']'
def ch(x):
    r=dict(d['declarations']+[["truth",2],["order",3],["option",2]])
    return '⟨'+quote(x)+','+str(r[x])+'⟩'
def val(k):
    v=d['pool'][k]
    if type(v)==int:return f'(.nat {v})'
    if v[0]=='tuple':return '(.tuple '+seq(val(t) for t in v[1])+')'
    if v[0]=='case':return f'(.case {ch(v[1])} {v[3]} {val(v[4])})'
    raise AssertionError(v)
def expr(n,s,env,seen):
    assert s not in seen; seen.add(s)
    x=defs[n]['sites'][s];k=x[0];at='⟨'+quote(n)+','+quote(s)+'⟩'
    def recur(t,scope=env):return expr(n,t,scope,seen)
    core=lambda tag,*a:'(.'+tag+' '+at+' '+' '.join(a)+')'
    if k=='local':return core('loc',str(env.index(x[1])))
    if k=='literal':return core('lit',val(x[1]))
    if k=='get':return core('get',recur(x[1]),recur(x[2]))
    if k=='length':return core('len',recur(x[1]))
    if k=='tuple':return core('tup',seq(recur(t) for t in x[1]))
    if k=='case':return core('cas',ch(x[1]),str(x[2]),recur(x[3]))
    if k=='let':return core('letIn',recur(x[1]),recur(x[2],[n+'.'+s]+env))
    if k=='call':return core('call',str(names.index(x[1])),seq(recur(t) for t in x[2]))
    if k=='prim':return core('prim','.'+x[1],*(recur(t) for t in x[2]))
    if k=='case_of':
        arms=seq('('+str(j)+', '+recur(t,['case-payload']+env)+')' for j,t in x[3])
        assert x[4] is None
        return core('caseOf',recur(x[1]),ch(x[2]),arms,'none')
    raise AssertionError(k)
def source():
    bodies=[]
    for n,df in defs.items():
        seen=set();e=expr(n,df['root'],[n+'.'+x for x in df['parameters']],seen)
        assert seen==set(df['sites'])
        bodies.append('⟨'+quote(n)+', '+str(len(df['parameters']))+', (.plain '+e+')⟩')
    ds=seq(ch(x[0]) for x in d['declarations'])
    print('import Shelf.Walk.ShortestShelf\nnamespace LoomE3.ShortestShelf\ndef boundSource : Program := ⟨'+ds+', '+seq(bodies)+', '+str(names.index(d['program']['entry']))+'⟩\ntheorem source_exact : program = boundSource := rfl\n#print axioms source_exact\nend LoomE3.ShortestShelf')
NO=('truth',0,())
YES=('truth',1,())
NONE=('option',0,())
def cv(k):
    x=d['pool'][k]
    if type(x)==int:return x
    if x[0]=='tuple':return tuple(cv(t) for t in x[1])
    return x[1],x[3],cv(x[4])
def call(df,name,args):
    f=df[name]
    env=dict(zip((name+'.'+p for p in f['parameters']),args,strict=True))
    def ev(s,env):
        x=f['sites'][s];k=x[0]
        r=lambda t:ev(t,env)
        if k=='local':return env[x[1]]
        if k=='literal':return cv(x[1])
        if k=='let':return ev(x[2],{**env,name+'.'+s:r(x[1])})
        if k=='call':return call(df,x[1],tuple(r(t) for t in x[2]))
        if k=='length':
            v=r(x[1]);return len(v) if type(v)==tuple and not (v and isinstance(v[0],str)) else NONE
        if k=='get':
            v,i=r(x[1]),r(x[2]); return v[i] if type(v)==tuple and not(v and isinstance(v[0],str)) and type(i)==int and 0<=i<len(v) else NONE
        if k=='prim':
            a,b=map(r,x[2])
            if type(a)!=int or type(b)!=int:return NONE
            return a+b if x[1]=='add' else max(0,a-b) if x[1]=='sub' else ('order',0 if a<b else 1 if a==b else 2,())
        if k=='case_of':
            v=r(x[1]);return r(dict(x[3])[v[1]]) if type(v)==tuple and len(v)==3 and v[0]==x[2] and v[1] in dict(x[3]) else NONE
        if k=='tuple':return tuple(r(t) for t in x[1])
        if k=='case':return x[1],x[2],r(x[3])
        raise AssertionError(k)
    return ev(f['root'],env)
def edge(u,v,w):return (u,v,(max(w,0),max(-w,0)))
def fin(n,s,t,g,S,T,P,ids):return (n,s,t,tuple(g),(0,tuple(S),tuple(T),tuple((max(p,0),max(-p,0)) for p in P),tuple(ids)))
def faults():
    # Frozen six edits swap a lexical direction or bypass a single guard; evaluate original and modified graph with no allowance.
    cases=[
      ('orientation','forward','s005',['local','forward.v'],
       (3,1,3,(edge(1,3,1),),(1,(1,0,0)))),
      ('forward','finiteEdge','s013',['literal','true'],
       fin(3,1,3,[edge(1,3,4),edge(1,2,1),edge(2,3,1)],[1,0,1],[1,1,1],[0,0,4],[1])),
      ('backward','finiteEdge','s019',['literal','true'],
       fin(3,1,3,[edge(1,3,4),edge(1,2,1),edge(2,3,1)],[1,1,1],[1,0,1],[0,0,4],[1])),
      ('tight equality','finite','s149',['case','shortest',0,'s151'],
       fin(2,1,2,[edge(1,2,2)],[1,1],[1,1],[0,1],[1])),
      ('adjacency','walk','s019',['let','s027','s030'],
       fin(3,1,3,[edge(2,3,1)],[1,0,1],[1,1,1],[0,0,1],[1])),
      ('negative strict','negative','s076',['call','le',['s077','s080']],
       (1,1,1,(edge(1,1,0),),(2,1,(),(1,),())))]
    for name,f,s,new,q in cases:
        # adjacency: replace comparison's false arm with the same continuation, preserves payload binder
        if name=='adjacency':new=copy.deepcopy(defs[f]['sites'][s]);new[3]=[[0,'s026'],[1,'s026']]
        mutant=copy.deepcopy(defs);old=mutant[f]['sites'][s];mutant[f]['sites'][s]=new
        before=call(defs,'check',(q,));after=call(mutant,'check',(q,))
        print(name,f,s,'old',old,'new',new,'q',q,'original',before,'mutant',after,'different',before!=after)
        assert before!=after
if sys.argv[2]=='source':source()
elif sys.argv[2]=='finiteTail':
    env=['case-payload']*3+['finite.s014','finite.s010','finite.s006','case-payload']+['finite.'+p for p in defs['finite']['parameters']]
    print('def finiteTailBody : Expr := '+expr('finite','s033',env,set()))
else:faults()
