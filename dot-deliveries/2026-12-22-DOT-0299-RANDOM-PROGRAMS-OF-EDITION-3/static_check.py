"""Independent finite document tree/catalogue/scope check; no model imports."""
import json
def validate(d,encoded):
    assert len(encoded)<=20000 and encoded[-1:]==b'\n'
    assert json.loads(encoded)==d
    assert set(d)==set('batch start context pool admissions offered grant declarations program selection builtin_pool'.split())
    assert d['context']['descriptors']['profile'] in ('a3a-pair','a3b-pair')
    assert d['context']['scope']=='serial-root' and d['context']['export']=='b'
    assert d['offered']==['h'] and set(d['admissions'])<= {'h'}
    assert all(r in d['pool'] for r in d['admissions'].values())
    assert d['context']['descriptors']['hash']=='e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e'
    assert all(type(x) is int and x>=0 for x in d['grant'].values())
    assert set(d['grant'])<= {'W','C'}
    choices={'option':2,'order':3,'truth':2,**d['declarations']}
    ps=d['pool'];resolved={}
    def pool(k,path):
        assert k in ps and k not in path
        if k in resolved:return resolved[k]
        v=ps[k]
        if type(v) is int:assert 0<=v<2**256;r=v
        elif v[0]=='natural':
            assert len(v)==3 and 1<=v[1]<=256 and len(v[2])==v[1] and set(v[2])<={'0','1'} and (v[1]==1 or v[2][-1]=='1')
            r=int(v[2][::-1],2)
        elif v[0]=='tuple':r=('tuple',tuple(pool(c,path|{k}) for c in v[1]))
        else:
            assert v[0]=='case' and choices[v[1]]==v[2] and 0<=v[3]<v[2]
            r=('case',v[1],v[3],pool(v[4],path|{k}))
        resolved[k]=r;return r
    for k in ps:pool(k,set())
    assert len(set(resolved.values()))==len(ps) and all(k in ps for k in d['builtin_pool'])
    defs=d['program']['definitions'];assert d['program']['entry']=='main'
    assert len(defs['main']['parameters'])==1 and 'root' in defs['main']
    assert sum(len(x['sites']) for x in defs.values())<=200
    priced={('main','entry')}
    for defname,z in defs.items():
        sites=z['sites'];seen=set();params=z['parameters'];assert params and len(params)==len(set(params))
        assert 'entry' not in sites and set(params).isdisjoint(sites)
        assert (('root' in z) != ('rules' in z))
        def pattern(p,bindings,prefix):
            if p[0]=='var':
                v=prefix+p[1];assert v not in bindings;bindings.add(v);return
            assert p[0]=='con' and 0<=p[2]<choices[p[1]] and len(p[3])<=1
            for sub in p[3]:pattern(sub,bindings,prefix)
        def walk(s,b,primitive=False):
            assert s in sites and s not in seen
            seen.add(s);n=sites[s];tag=n[0]
            if tag not in ('let','case_of'):priced.add((defname,s))
            if tag=='local':assert n[1] in b
            elif tag=='literal':assert n[1] in ps
            elif tag=='let':
                walk(n[1],b);walk(n[2],b|{defname+'.'+s})
            elif tag=='tuple':
                for child in n[1]:walk(child,b)
            elif tag=='case':assert 0<=n[2]<choices[n[1]];walk(n[3],b)
            elif tag=='case_of':
                assert d['context']['descriptors']['profile']=='a3b-pair'
                walk(n[1],b);ns=[x[0] for x in n[3]];count=choices[n[2]]
                assert len(ns)==len(set(ns)) and all(0<=x<count for x in ns)
                assert n[4] is not None or set(ns)==set(range(count))
                for i,(_,child) in enumerate(n[3]):walk(child,b|{defname+'.'+s+'.b'+str(i)})
                if n[4] is not None:walk(n[4],b)
            elif tag=='call':
                assert n[1] in defs and len(n[2])==len(defs[n[1]]['parameters'])>0
                for child in n[2]:walk(child,b)
            elif tag in ('prim','get','length'):
                cs=n[2] if tag=='prim' else n[1:]
                assert len(cs)==(1 if tag=='length' else 2)
                if tag=='prim':assert n[1] in ('add','sub','compare')
                for child in dict.fromkeys(cs):
                    x=child
                    while sites[x][0]=='let':x=sites[x][2]
                    assert sites[x][0]!='case_of'
                    walk(child,b)
            else:raise AssertionError(tag)
        if 'root' in z:walk(z['root'],{defname+'.'+p for p in params})
        else:
            assert d['context']['descriptors']['profile']=='a3b-pair' and z['rules']
            for i,r in enumerate(z['rules']):
                assert len(r['patterns'])==len(params);b=set()
                for p in r['patterns']:pattern(p,b,defname+'.r'+str(i)+'.')
                walk(r['body'],b)
        assert seen==set(sites)
    sched=d['context']['schedule']
    if sched!='no-external-interruption':
        assert set(sched)=={'selection','after','cause'}
        assert tuple(sched['selection'][:2]) in priced and sched['selection'][2]>0
        assert sched['after'] in ('before-quote','hold','commit')
    assert tuple(d['selection'][:2]) in priced and d['selection'][2]>0
    if not d['admissions']:
        assert set(d['grant'])=={'W','C'}
        return 'intended-unadmitted-handle'
    return 'admitted-candidate' if set(d['grant'])=={'W','C'} else 'intended-missing-required-grant'
