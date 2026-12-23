"""Independent finite arithmetic audit. Does not import either model or symbolic code."""
import csv,hashlib,json,random
from itertools import combinations
from pathlib import Path
root=Path.cwd()
bindings=json.loads((root/'INPUT_BINDINGS.json').read_bytes())
for row in bindings['files']:
    data=(root.parent/'inputs'/row['path']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==row['sha256']
r=list(csv.DictReader(open('PANEL.csv')))
assert len(r)==1303 and len({x['id'] for x in r})==1303
# Distinct direct proof of the counted quantities:
# every increasing clique ending in u occasions exactly one successful lowest scan u+1;
# every prefix clique has one filter look for each unordered pair of its available candidates.
rng=random.Random(264)
for d in r:
    n=int(d['n']); assert n<=17
    pairs=list(combinations(range(n),2))
    name=d['id']
    if name.startswith('G'):
        mask=int(name.split('-')[1])
        E={e for j,e in enumerate(pairs) if mask//(2**j)%2==1}
    elif name.startswith('R'):
        assert n==rng.randint(1,10)
        E={e for e in pairs if rng.random()<0.5}
    else:
        E={e for e in pairs if any((e[1]-e[0]-j*j)%n==0 for j in range(1,n))}
    Q=0;L=0;T=0;best=0
    for k in range(n+1):
        for cl in combinations(range(n),k):
            if not all(e in E for e in combinations(cl,2)):continue
            Q+=1;best=k
            first=1+cl[-1] if cl else 0
            T+=first
            avail=sum(all((u,j) in E for u in cl) for j in range(first,n))
            L+=avail*(avail-1)//2
    assert (int(d['maximum']),int(d['cliques']),int(d['raw_looks']))==(best,Q,L)
    for a in 'ABC':assert int(d[a+'_tests'])==T and int(d[a+'_looks'])==Q-1
hist=json.loads(Path('TARIFF-HISTOGRAM.json').read_text());s=json.loads(Path('COUNTS.json').read_text())
for a in ('raw','A','B','C'):
    for key,k in [('W','w'),('C','c')]:
        assert sum(e[k]*e['count'] for e in hist[a])==sum(int(d[a+'_'+key]) for d in r)==s['all'][a][key]
    assert sum(e['count'] for e in hist[a])==sum(int(d[a+'_paid']) for d in r)==s['all'][a]['paid']
for n,v in json.loads(Path('SYMBOLIC.json').read_text()).items():
    for a in ('raw','A','B','C'):
        rows=v[a]['rows']
        for row in rows.values():
            assert row['subtotal']==[row['count']*z for z in row['single_Wlo_Whi_Clo_Chi']]
        assert v[a]['total_Wlo_Whi_Clo_Chi']==[sum(row['subtotal'][i] for row in rows.values()) for i in range(4)]
print('PASS: 21 exact input hashes; 1303 fixture identity, maximum, Q, T, L counts; all 4 meter totals; 8 symbolic row-table sums')
