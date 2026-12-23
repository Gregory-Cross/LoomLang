"""Independent static tree & normalized-record audit, not reader/admission."""
from pathlib import Path
from collections import Counter
import json,hashlib
P=Path(__file__).parent
def load(f):return [json.loads(s) for s in (P/f).read_text().splitlines()]
docs,old,new=map(load,('DOCUMENTS.jsonl','OLD.jsonl','NEW.jsonl'))
inputs=json.loads((P/'INPUT_BINDINGS.json').read_text())
for r in inputs['files']:assert hashlib.sha256((P.parent/'inputs'/r['path']).read_bytes()).hexdigest()==r['sha256']
sites=calls=positions=refusals=0
for d,o,n in zip(docs,old,new):
    assert d['start']==o['start']==n['start']
    defs=d['program']['definitions'];pool=d['pool'];decl={'option':2,'order':3,'truth':2,**dict(d['declarations'])}
    def content(k,seen=()):
        assert k not in seen
        v=pool[k]
        if type(v)==int:return ('n',v)
        if v[0]=='tuple':return ('t',tuple(content(c,(*seen,k)) for c in v[1]))
        assert v[0]=='case' and decl[v[1]]==v[2] and 0<=v[3]<v[2]
        return ('c',*v[1:4],content(v[4],(*seen,k)))
    assert len(set(content(x) for x in pool))==len(pool)
    for f,defn in defs.items():
        ss=defn['sites'];sites+=len(ss);params=defn['parameters'];assert len(params)==len(set(params)) and not(set(params)&set(ss))
        visited={}
        def walk(s,env,repeat=False):
            nonlocal_warning=None
            if s in visited:assert repeat and visited[s]==env;return
            visited[s]=env
            k,*a=ss[s]
            if k=='literal':assert a[0] in pool;return
            if k=='local':assert a[0] in env;return
            if k=='let':walk(a[0],env);walk(a[1],env+(f+'.'+s,));return
            if k=='case_of':
                assert a[1] in decl and len({j for j,b in a[2]})==len(a[2]);walk(a[0],env)
                assert a[3]!=None or set(j for j,b in a[2])==set(range(decl[a[1]]))
                for i,(j,b) in enumerate(a[2]):assert 0<=j<decl[a[1]];walk(b,env+(f+'.'+s+'.b'+str(i),))
                if a[3]!=None:walk(a[3],env)
                return
            if k=='call':
                assert a[0] in defs and len(a[1])==len(defs[a[0]]['parameters']) and a[1]
                for c in a[1]:walk(c,env)
                return
            if k=='case':
                assert a[0] in decl and 0<=a[1]<decl[a[0]];walk(a[2],env);return
            if k=='prim':
                assert len(a[1])==2 and a[0] in ('add','sub','compare')
                for i,c in enumerate(a[1]):
                    # B14 direct analysis including peeled lets
                    t=c
                    while ss[t][0]=='let':t=ss[t][2]
                    assert ss[t][0]!='case_of'
                    walk(c,env,i==1 and c==a[1][0])
                return
            if k in ('get','length'):
                for c in a:
                    t=c
                    while ss[t][0]=='let':t=ss[t][2]
                    assert ss[t][0]!='case_of';walk(c,env)
                return
            assert k=='tuple'
            for c in a[0]:walk(c,env)
        if 'root' in defn:walk(defn['root'],tuple(f+'.'+p for p in params))
        else:
            for i,r in enumerate(defn['rules']):
                assert len(r['patterns'])==len(params)
                def collect(p):
                    if p[0]=='var':return [p[1]]
                    assert p[0]=='con' and p[1] in decl and 0<=p[2]<decl[p[1]] and len(p[3])<=1
                    return [v for ch in p[3] for v in collect(ch)]
                names=[x for p in r['patterns'] for x in collect(p)];assert len(names)==len(set(names))
                walk(r['body'],tuple(f+'.r'+str(i)+'.'+x for x in names))
        assert set(visited)==set(ss)
        calls+=sum(n[0]=='call' for n in ss.values());positions+=sum(len(n[2]) for n in ss.values() if n[0]=='call')
    W=d['grant']['W'];C=d['grant']['C'];paid=0;t=1;miss=1
    for x,y in zip(o['rows'],n['rows']):
        assert x['kind']==y['kind']; 
        if x['kind']!='event':continue
        for field in ('loc','row','activation','prefix','pre','debit','terminal','remaining','origins','suppliers'):assert x[field]==y[field]
        assert x['prefix']==paid and x['pre']==[W,C]
        if x['terminal']=='commit':paid+=1;assert x['commit']==paid;W-=x['debit'][0];C-=x['debit'][1]
        else:
            refusals+=1;assert x['debit']==[0,0] and 'formation' not in y
        assert [W,C]==x['remaining']
        if 'formation' in y:
            assert y['result']=={'ref':['formed',t]};t+=1
            if not x['interned']:
                assert x['result']=={'ref':['formed',miss]};miss+=1
    assert [W,C]==o['available']==n['available'] and o['committed']==n['committed']==paid
    assert len(o['rows'])==len(n['rows']) and o['next_ordinal']==miss and n['next_ordinal']==t
assert len(docs)==len(old)==len(new)==30
print('input hashes',len(inputs['files']),'documents',len(docs),'written sites',sites,'written calls',calls,'written call argument positions',positions,'unpaid attempted rows',refusals)
