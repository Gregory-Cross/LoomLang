"""Separate public hash and JSON key-overhead checks, plus fixed tiny controls."""
from pathlib import Path
import csv,json,hashlib,sys
from model import Model,N,NONE,EMPTY,seed,encode,length,sites,max_static_paid,projection_shape_from_text
from bounds import Envelope,selective_bound
from collections import Counter
p=Path(__file__).parent
b=json.loads((p.parent/'public-inputs.json').read_text())
for r in b['files']:
    assert hashlib.sha256((p.parent/'inputs'/r['path']).read_bytes()).hexdigest()==r['sha256']
assert len(b['files'])==42
rows=list(csv.DictReader((p/'SCHEMA-FIXED.tsv').open(),delimiter='\t'))
for row in rows:
    keys=row['keys'].split(',')
    a=json.dumps(dict.fromkeys(keys),separators=(',',':'),ensure_ascii=False).encode()
    assert int(row['fixed_key_punctuation_bytes_no_LF'])==len(a)-4*len(keys)
assert len(rows)==93
m=json.loads((p/'MODEL.json').read_text())
assert len(m['results'])==648
assert sum(r['bytes'] for r in m['results'])==m['total_bytes']==5066191
assert sum(r['records'] for r in m['results'])==m['total_records']==3042
assert sum(r['paid'] for r in m['results'])==m['total_paid']==2214
assert all(r['bytes']<=min(r['coarse_upper'],r['upper'],r['selective_upper']) for r in m['results'])
assert sum(v['count'] for v in m['line_ratios'].values())==3042
assert all(v['max_ratio']<=1 for v in m['line_ratios'].values())
# Small boundary controls independent of panel: zero-slot formed tuple, Length
# of existing empty tuple, and Get result none from zero slots.
cases=[(N('tuple','root'),EMPTY),(N('length','root',(N('literal','subject',value=EMPTY),)),0),
       (N('get','root',(N('literal','subject',value=EMPTY),N('literal','index',value=0))),NONE)]
extras=[]
for i,(root,answer) in enumerate(cases):
    mm=Model(648+i,root,'small-boundary',1,[128,64]);seed(mm,root)
    t,a=mm.run();assert t.v==answer
    actual=sum(length(l)+1 for l in mm.lines)
    e=Envelope(raw_name=40,grant_digits=3,raw_number_digits=3,choice_count=3,count_digits=1,arity=4,frame_count=1,
               ancestors=len(sites(root)),work=128,construction=64,paid=max_static_paid(root),structural=0)
    an,ch=projection_shape_from_text(root,64,1);upper=e.run_bound(e.projection_shape_bound(an,ch))
    assert actual<=upper
    extras.append({'op':root.op,'actual':actual,'bound':upper,'paid':mm.prefix})
print(sys.version); print('42 hashes verified, 93 independent key-overhead checks, 648 final summaries verified, 3 additional small boundary controls',json.dumps(extras))
