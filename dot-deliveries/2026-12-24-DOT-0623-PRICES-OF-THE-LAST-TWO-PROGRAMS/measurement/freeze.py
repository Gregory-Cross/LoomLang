import pathlib,json,hashlib,ast,re
from measure import start,sha
D=pathlib.Path(__file__).parent
q=D.parent
(D/'starts').mkdir(exist_ok=True)
rows=[]
p=q/'delivery/NET-FORECAST.json';net=json.loads(p.read_text())
for r in net:
    n,W,C,cs=r['n'],r['W'],r['C'],r['cs']
    assert cs==[[j,j+1] for i in range(1,n) for j in range(i-1,-1,-1)] and all(0<=a<b<n for a,b in cs)
    data=[n,cs]; b=start(18,data,W,C);name=f'net-{n:02}'
    (D/f'starts/{name}.json').write_bytes(b)
    rows.append(dict(name=name,program=18,n=n,comparators=len(cs),expected_result='sorting.0(⟨⟩)',forecast_paid=[W,C],start_sha256=sha(b),forecast_source='NET-FORECAST.json',forecast_source_sha256=sha(p.read_bytes()),grant={'W':W,'C':C}))
p=q/'sieve-helper/FORECAST.tsv'
for line in p.read_text().splitlines():
    n,a,bc=line.split(' ',2);n=int(n);a=int(a);W,C=ast.literal_eval(bc)
    trial=sum(all(i%d for d in range(2,int(i**0.5)+1)) for i in range(2,n));assert trial==a
    b=start(19,n,W,C);name=f'sieve-{n:04}'
    (D/f'starts/{name}.json').write_bytes(b)
    rows.append(dict(name=name,program=19,n=n,expected_result=a,forecast_paid=[W,C],start_sha256=sha(b),forecast_source='FORECAST.tsv',forecast_source_sha256=sha(p.read_bytes()),grant={'W':W,'C':C}))
(D/'FROZEN.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:print(r['name'],r['expected_result'],r['forecast_paid'],r['start_sha256'])
