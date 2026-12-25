"""Recount fixed signs; UNKNOWN retained. Uses exact rational rates."""
from pathlib import Path
import csv,json,collections,sys
from fractions import Fraction
d=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
rows=list(csv.DictReader((d/'CASES.tsv').open(),delimiter='\t'))
assert len(rows)==40 and len({x['ID'] for x in rows})==40
assert collections.Counter(x['Group'] for x in rows)=={'success':30,'fail':8,'repeat':2}
signs='ABRTENF'
assert all(all(x[k] in 'YNU' and len(x[k])==1 for k in signs) for x in rows)
out={}
for k in signs:
    z={}
    for g in ('success','failure_or_repeat'):
        table=[x for x in rows if (x['Group']=='success')==(g=='success')]
        c={v:sum(x[k]==v for x in table) for v in 'YNU'}
        n=len(table);den=c['Y']+c['N']
        z[g]={'n':n,**c,'known_rate':str(Fraction(c['Y'],den)) if den else None,
              'lo':str(Fraction(c['Y'],n)),'hi':str(Fraction(c['Y']+c['U'],n)),
              'ids':{v:[x['ID'] for x in table if x[k]==v] for v in 'YNU'}}
    z['strict_separation']=Fraction(z['success']['lo'])>Fraction(z['failure_or_repeat']['hi'])
    out[k]=z
gate=lambda x:all(x[k]=='Y' for k in 'ABNEF') and (x['R']=='Y' or x['T']=='Y')
gate_ids={g:[x['ID'] for x in rows if (x['Group']=='success')==(g=='success') and gate(x)] for g in ('success','failure_or_repeat')}
out['gate']=gate_ids
if '--write' in sys.argv:(d/'COUNTS.json').write_text(json.dumps(out,indent=2)+'\n')
else:assert out==json.loads((d/'COUNTS.json').read_text())
for k in signs:
    z=out[k];a=z['success'];b=z['failure_or_repeat']
    print(k,'success',a['Y'],a['N'],a['U'],a['known_rate'],a['lo'],a['hi'],'fail/repeat',b['Y'],b['N'],b['U'],b['known_rate'],b['lo'],b['hi'],'strict',z['strict_separation'])
print('Gate',len(gate_ids['success']),len(gate_ids['failure_or_repeat']),gate_ids)
