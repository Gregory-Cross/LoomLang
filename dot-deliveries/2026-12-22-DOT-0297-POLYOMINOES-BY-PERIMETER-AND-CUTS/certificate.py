"""Check witness lists without running any polyomino enumeration or model."""
from collections import Counter
import json
from pathlib import Path
# Independently read Jensen (2000 preprint, 2001 journal), Table II.
expected=(0,1,2,6,19,63,216,760,2725,9910)
tables=json.loads(Path('TABLES.json').read_bytes())
def components(vertices,edges,removed=None):
    labels={v:v for v in vertices if v!=removed}
    for a,b in edges:
        if a==removed or b==removed:continue
        x,y=labels[a],labels[b]
        if x!=y:
            for k in labels:
                if labels[k]==y:labels[k]=x
    return len(set(labels.values()))
for n in range(1,10):
    seen=set();bins=Counter()
    for file in sorted(Path('.').glob(f'CERT-{n}-*.json')):
        data=json.loads(file.read_bytes());assert len(data)<=3000
        for p,c,row in data:
            assert len(row)==n and row==sorted(set(row)) and all(type(u) is int and 0<=u<100 for u in row)
            assert min(u%10 for u in row)==0 and min(u//10 for u in row)==0
            code=tuple(row);assert code not in seen;seen.add(code)
            edges=[(a,b) for i,a in enumerate(row) for b in row[i+1:] if abs(a%10-b%10)+abs(a//10-b//10)==1]
            assert components(row,edges)==1
            assert p==4*n-2*len(edges) and c==sum(components(row,edges,v)>1 for v in row)
            bins[p,c]+=1
    assert len(seen)==expected[n]
    assert [[p,c,k] for (p,c),k in sorted(bins.items())]==tables[str(n)]
    print(n,'distinct fixed shapes checked',len(seen),'bins',len(bins))
