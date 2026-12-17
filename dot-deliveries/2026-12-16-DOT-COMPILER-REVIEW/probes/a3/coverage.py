"""Read only published M2 A1 freeze. Pass repo root. No compiler invocation."""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
import json, sys
base=Path(sys.argv[1])/'compiler/m2/frozen/A1'
def table(batch,name):
    return json.loads((base/('batch-'+batch)/(name+'.json')).read_bytes())
def records(batch,key):
    return [json.loads(s) for s in (base/('batch-'+batch)/'streams'/(key+'.jsonl')).read_bytes().splitlines()]
def private(batch,key):
    return [e for e in records(batch,key) if e.get('kind')=='private-event']
work=defaultdict(set)
for j in 'AB':
    root=base/('batch-'+j)
    rows=table(j,'CONTROLS')['rows']
    print(j, len(rows), 'by first piece',dict(Counter(r['first_piece'] for r in rows)), 'expected cleanup',dict(Counter(r['cleanup'] for r in rows)))
    files=set()
    for r in rows:
        for key in ('stream','emitted_offer'):
            if not r.get(key):continue
            ref=r[key]
            p=(root/ref['path']).resolve()
            assert p.parent==(root/('streams' if key=='stream' else 'offers')).resolve()
            data=p.read_bytes()
            assert len(data)==ref['bytes'] and sha256(data).hexdigest()==ref['sha256']
            if key=='stream':files.add(p.stem)
    assert files=={p.stem for p in (root/'streams').glob('*.jsonl')}
    print(j,len(files),'indexed stream files; listed stream and offer lengths and digests verified')
    for k in sorted(files):
        for v in private(j,k):
            if v.get('event') not in ('add','sub') or v.get('phase')!='WorkCheck':continue
            w=v['fragments'][-1]['width_evidence']
            work[(v['event'],w['classification'],str(w['deficit_image']))].add((j,v['start']))
for k,v in sorted(work.items()):print(k, sorted(v))
for j,t in [('A','INVOICES'),('B','CHECKS')]:
    c=n=0
    for k,vs in table(j,t).items():
        if not isinstance(vs,list):continue
        ev=private(j,k)
        assert len(ev)==len(vs)
        for e,v in zip(ev,vs):
            if j=='A':
                assert all(v[f]==e[f] for f in ('site','visit','phase','settled'))
                assert not e['requested'] or e['requested'][0]==v['work']
            else:
                assert [e[f] for f in ('site','visit','phase','committed_prefix_after','committed_pair')]==v
        n+=len(vs);c+=1
    print(j,t, c,'event arrays,', n,'entries agree on selected fields')
def bits(x):return max(1,x.bit_length())
counts=Counter()
for row in table('A','AW'):
    k=row['obligation']
    x,y=row['operands']
    a,b=bits(x),bits(y)
    m=max(a,b)
    add=int(k[2:]) not in range(5,13)
    c=bits(x+y if add else max(0,x-y))
    w=a+b+(m+1 if add else a)+4*bits(2*(a+b+2))+2*(m+1)
    for ob in ('ordinary','linked-exact'):
        key=k+'-'+ob
        ev=private('A',key)
        assert len(ev)==4
        e=ev[-1]
        assert e['event']==('add' if add else 'sub')
        assert [e['initial'][0]-3,e['initial'][1]]==e['balances_before']
        W,C=e['balances_before']
        ph='WorkCheck' if W<w else 'ConstructionCheck' if C<c else 'Commit'
        assert e['phase']==ph and e['requested'][0]==w
        assert e['settled']==([W-w,C-c] if ph=='Commit' else [W,C])
        assert table('A','INVOICES')[key][-1]['offline_width']==c
        counts[ph]+=1
print('AW independently recomputed work, offline width, phase, settlement across both observers',dict(counts))
r={x['receipt']:x for x in rows}
rc=table('B','RECEIPTS')
obs=table('B','OBSERVATIONS')
assert len(r)==len(rows) and r.keys()==rc.keys()==obs.keys()
assert all(rc[k]['image_binding']==r[k]['image_binding'] and rc[k]['selection']==k for k in rc)
print('B receipt keys and observation keys coincide;',dict(Counter(v['compiled_receipt'] for v in rc.values())))
print('B distinct formal tuples',len({tuple(v['formal']) for v in rc.values()}),'distinct (offer,stream) digest pairs',len({(v['emitted_offer']['sha256'],v['stream']['sha256']) for v in rows}))
k,l=('healthy/CB4/ordinary/development','A431/CB4/ordinary/development')
assert rc[k]['formal']==rc[l]['formal']
assert all(r[k][key]['sha256']==r[l][key]['sha256'] for key in ('emitted_offer','stream'))
for key in (k,l):
    a=r[key]['account']
    print(key,a['raw_S2'],'held before close',a['held_before_close'],'backstop',a['backstop_releases'],'expected cleanup',a['cleanup'])
