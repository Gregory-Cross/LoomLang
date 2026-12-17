"""No runs: inspect only tracked A-1 expectations. Usage python3 -B a6_ledger.py PATH_TO_CHECKOUT."""
from pathlib import Path
from collections import Counter,defaultdict
import sys,json,hashlib
p=Path(sys.argv[1])/'compiler/m2/frozen/A1'
def tables(batch,filename='CONTROLS'): return json.loads((p/('batch-'+batch)/(filename+'.json')).read_bytes())
def bound(batch,b):
    path=p/('batch-'+batch)/b['path']
    assert path.resolve().is_relative_to((p/('batch-'+batch)).resolve())
    assert path.parts[-2] in ('streams','offers','reference-inputs')
    raw=path.read_bytes()
    assert len(raw)==b['bytes'] and hashlib.sha256(raw).hexdigest()==b['sha256']
    return raw
a=tables('A')['rows']
s=[r for r in a if r['comparison']=='exact agreement']
print(len(a),'A rows;',len(s),'called exact agreement;',dict(Counter(r['terminal_class'] for r in s)))
for row in s:
    if row['terminal_class']!='pre-entry refusal': continue
    lines=bound('A',row['stream']).splitlines()
    assert len(lines)==1 and json.loads(lines[0])['kind']=='pre-entry'
    print(row['stream']['path'],json.loads(lines[0])['report']['cause'])
b=tables('B')['rows']; br=tables('B','RECEIPTS'); ob=tables('B','OBSERVATIONS')
print(len(b),'B rows;',len(br),'receipt keys;',sum(x['compiled_receipt'].startswith('NOT RUN') for x in br.values()),'compiled NOT RUN')
assert {x['receipt'] for x in b}==set(br)==set(ob)
keyed=defaultdict(list)
for r in b:
    t=r['receipt']
    k=(r['observer'],r['build_mode'],*(r[f]['sha256'] for f in ('subject','emitted_offer','reference_input','stream','stderr')),r['reference_exit'],*br[t]['formal'])
    keyed[k].append(r)
different=[v for v in keyed.values() if len(set(r['cleanup'] for r in v))>1]
print(len(different),'groups of equal-bound rows with different expected cleanup')
for v in different:
    print(' '.join(r['receipt']+'='+r['cleanup'] for r in v))
    for key in ('emitted_offer','reference_input','stream','stderr'):
        assert len(set(bound('B',r[key]) for r in v))==1
    if any(r['receipt']=='A431/CB4/ordinary/development' for r in v):
        for r in v: print('  ',r['receipt'],r['stream']['bytes'],'bytes',r['stream']['sha256'],ob[r['receipt']]['kind'])
