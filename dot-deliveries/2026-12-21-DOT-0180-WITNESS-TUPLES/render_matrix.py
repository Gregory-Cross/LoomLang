"""Readable per-mutant outcomes derived from exact score JSON (no new runs)."""
import csv,json
from pathlib import Path
from mutants import spec

def label(hit):
    if hit is None:
        return 'none'
    c=hit['change']
    where=(hit['panel']+'/'+hit['file']+'/'+hit['observer'])
    if c.get('at'):
        a,b,n=c['at'];where+=f' at {a}.{b}@{n}'
    return where+': '+str(c['field'])+' '+json.dumps(c['old'],ensure_ascii=False,sort_keys=True)+\
           ' -> '+json.dumps(c['new'],ensure_ascii=False,sort_keys=True)

d=json.loads(Path('MUTATION-RESULTS.json').read_text())
with Path('FIRST-DETECTORS.tsv').open('w',encoding='utf-8',newline='') as f:
    out=csv.writer(f,delimiter='\t',lineterminator='\n')
    cols=('ordinary','linked-exact','frozen-private','unbound-model-record')
    out.writerow(['mutation','family','standing','change',*cols,'mutated_caps'])
    for row in d['single']:
        k=row['ids'][0]
        r=spec(k)
        out.writerow([k,r['family'],r['standing'],r['fault'],
                     *[label(row['first'][col]) for col in cols],row['counts'].get('mutant CAPPED',0)])
