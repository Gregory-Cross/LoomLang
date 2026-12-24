"""Generate independent Lean constructor term from exact program07 source graph; no proof code read."""
import hashlib,json,pathlib,sys
p=pathlib.Path(sys.argv[1]); raw=p.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ace28d4c6c9148d6f5ae1d5b65c089f28cfacb8ae2a40f1b142836c7a13eced9'
d=json.loads(raw); prog=d['program']; defs=prog['definitions']; names=list(defs)
assert names==['main','minus'] and prog['entry']=='main' and d['declarations']==[] and d['builtin_pool']==[]
def quote(x):return json.dumps(x,ensure_ascii=True)
def seq(xs):return '['+', '.join(xs)+']'
def site(n,s):return '⟨'+quote(n)+','+quote(s)+'⟩'
def expr(n,s,env,seen):
    assert s not in seen; seen.add(s)
    x=defs[n]['sites'][s]; k=x[0]; at=site(n,s)
    def recur(t,scope=env):return expr(n,t,scope,seen)
    core=lambda tag,*args:'(.'+tag+' '+at+' '+' '.join(args)+')'
    if k=='local': return core('loc',str(env.index(x[1])))
    if k=='literal':
        v=d['pool'][x[1]]; assert type(v)==int and v>=0
        return core('lit',f'(.nat {v})')
    if k=='get': return core('get',recur(x[1]),recur(x[2]))
    if k=='let': return core('letIn',recur(x[1]),recur(x[2],[n+'.'+s]+env))
    if k=='call':return core('call',str(names.index(x[1])),seq(recur(t) for t in x[2]))
    if k=='prim':
        assert x[1] in ('compare','sub') and len(x[2])==2
        return core('prim','.'+x[1],*(recur(t) for t in x[2]))
    raise AssertionError(k)
bodies=[]
for n,df in defs.items():
    seen=set()
    if 'root' in df:
        e=expr(n,df['root'],[n+'.'+x for x in df['parameters']],seen)
        b='(.plain '+e+')'
    else:
        rs=[]
        for i,r in enumerate(df['rules']):
            assert len(r['patterns'])==len(df['parameters'])
            ps=[];env=[]
            for q in r['patterns']:
                if q[0]=='con':
                    assert q[1]=='order' and q[3]==[]
                    ps.append(f'(.con0 order {q[2]})')
                elif q[0]=='var':
                    ps.append('.var');env.append(n+'.r'+str(i)+'.'+q[1])
                else:raise AssertionError(q)
            rs.append('⟨'+seq(ps)+', '+expr(n,r['body'],env,seen)+'⟩')
        b='(.ruled '+seq(rs)+')'
    assert seen==set(df['sites'])
    bodies.append('⟨'+quote(n)+', '+str(len(df['parameters']))+', '+b+'⟩')
print('import Shelf.Seven\nnamespace LoomE3.ShelfSeven\ndef boundSource : Program := ⟨[], '+seq(bodies)+', 0⟩\ntheorem source_exact : program = boundSource := rfl\n#print axioms source_exact\nend LoomE3.ShelfSeven')
