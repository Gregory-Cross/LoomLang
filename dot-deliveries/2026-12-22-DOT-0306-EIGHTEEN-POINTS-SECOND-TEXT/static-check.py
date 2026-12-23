"""Independent structural inspection of the frozen start (no evaluator, no generator import)."""
import json,pathlib,collections
p=pathlib.Path(__file__).resolve().parent/'SELFCHECK-start.json'
d=json.loads(p.read_bytes());defs=d['program']['definitions'];pool=d['pool']
assert len(d['offered'])==1 and len(defs[d['program']['entry']]['parameters'])==1
choices={'option':2,'order':3,'truth':2}|dict(d['declarations'])
counts=collections.Counter()
for f,b in defs.items():
    sites=b['sites'];pars=b['parameters'];seen=set()
    assert f and '.' not in f and len(set(pars))==len(pars) and not set(pars)&set(sites)
    assert 'entry' not in sites and 'entry' not in pars
    def walk(o,env):
        assert o in sites and o not in seen,(f,o)
        seen.add(o);t,*a=sites[o];counts[t]+=1
        if t=='local':assert a[0] in env
        elif t=='literal':assert a[0] in pool
        elif t=='call':
            target,args=a;assert target in defs and len(args)==len(defs[target]['parameters'])>0
            for x in args:walk(x,env)
        elif t=='prim':
            op,args=a;assert op in ('add','sub','compare') and len(args)==2
            for x in args:
                y=x
                while sites[y][0]=='let':y=sites[y][2]
                assert sites[y][0]!='case_of',(f,o,x)
                walk(x,env)
        elif t=='length' or t=='get':
            assert len(a)==(1 if t=='length' else 2)
            for x in a:
                y=x
                while sites[y][0]=='let':y=sites[y][2]
                assert sites[y][0]!='case_of'
                walk(x,env)
        elif t=='let':
            walk(a[0],env);walk(a[1],env|{f+'.'+o})
        elif t=='case_of':
            sub,name,arms,otherwise=a;assert name in choices
            nums=[x[0] for x in arms];assert len(nums)==len(set(nums)) and all(0<=j<choices[name] for j in nums)
            assert otherwise is not None or len(nums)==choices[name]
            walk(sub,env)
            for pos,(_,body) in enumerate(arms):walk(body,env|{f+'.'+o+'.b'+str(pos)})
            if otherwise is not None:walk(otherwise,env)
        else:raise AssertionError(t)
    if 'root' in b:walk(b['root'],{f+'.'+x for x in pars})
    else:
        assert b['rules']
        def vars_of(p):
            if p[0]=='var':return [p[1]]
            assert p[0]=='con' and p[1] in choices and 0<=p[2]<choices[p[1]] and len(p[3])<=1
            return vars_of(p[3][0]) if p[3] else []
        for r,rule in enumerate(b['rules']):
            assert len(rule['patterns'])==len(pars)
            vs=[x for q in rule['patterns'] for x in vars_of(q)]
            assert len(set(vs))==len(vs)
            walk(rule['body'],{f+'.r'+str(r)+'.'+x for x in vs})
        assert all(q[0]=='var' for q in b['rules'][-1]['patterns'])
    assert seen==set(sites),(f,set(sites)-seen)
vals={};visiting=set()
def val(x):
    if x in vals:return vals[x]
    assert x not in visiting and x in pool
    visiting.add(x);v=pool[x]
    if type(v) is int:assert v>=0;r=('N',v)
    elif v[0]=='tuple':r=('T',tuple(val(y) for y in v[1]))
    else:
        assert v[0]=='case' and v[1] in choices and v[2]==choices[v[1]] and 0<=v[3]<v[2]
        r=('C',v[1],v[3],val(v[4]))
    visiting.remove(x);vals[x]=r;return r
for x in pool:val(x)
assert len(set(vals.values()))==len(pool)
print('Definitions',len(defs),'sites',sum(counts.values()),'site kinds',dict(counts),'unique pool',len(pool))
g=vals[d['admissions'][d['offered'][0]]]
assert g[0]=='T' and len(g[1])==17
for i,row in enumerate(g[1]):
    assert row[0]=='T' and len(row[1])==17
    for j,x in enumerate(row[1]):
        assert x==('N',int(i!=j and any((s*s+i-j)%17==0 for s in range(1,17))))
print('All 289 mathematical cells match square-root existence')
print('Connected tree, resolved scope, arity, total rule fallback and B14 screen checks PASS; full live evaluator NOT implied')
