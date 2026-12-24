"""Recompute aggregate ratios from the explicitly bound compiler-hour MEASURED.md.
No compiler/runtime invocation; no event records or profiling metadata.
"""
import json,hashlib,re,sys
from pathlib import Path
p=Path(sys.argv[1]); raw=p.read_bytes()
# The expected digest is in INPUT_BINDINGS; check it here for standalone replay.
mp=Path(sys.argv[2]); manifest=json.loads(mp.read_text());bound=[]
for shard in manifest['shards']:
    data=(mp.parent/shard['path']).read_bytes();assert hashlib.sha256(data).hexdigest()==shard['sha256'];assert len(data)==shard['bytes'];bound.extend(json.loads(data))
entry=next(x for x in bound if x['path'].endswith('2026-12-24-compiler-hour/MEASURED.md'))
assert hashlib.sha256(raw).hexdigest()==entry['sha256']
s=raw.decode('utf-8')
# Parse only the published aggregate median and computation-only table.
rows={}
for ln in s.splitlines():
 if not ln.startswith('| '):continue
 cols=[c.strip().replace('**','').replace(',','') for c in ln.strip('|').split('|')]
 if len(cols)!=6:continue
 name=cols[0]
 try: row=[float(c) for c in cols[1:]]
 except ValueError: continue
 rows[name]=row
keys=['record MB','evaluator with record','compiled with record','*trial:* compiled answer and price only','the same compiled with `-O2`']
assert all(k in rows for k in keys),rows.keys()
# Computation-alone labels are distinct from process-inclusive historical labels.
a=rows['Loom answer and price only (INFERENCE: a difference)'];b=rows['Python'];c=rows['C']
rec=rows['compiled with record'];bare=rows['*trial:* compiled answer and price only'];o2=rows['the same compiled with `-O2`'];ev=rows['evaluator with record'];mb=rows['record MB']
out=[]
for i,n in enumerate(['08','12','16','18','19']):
 out.append(dict(program=n,record_MB=mb[i],historical_ms=dict(evaluator_with_record=ev[i],compiled_with_record=rec[i],answer_price_trial=bare[i],same_trial_O2=o2[i]),historical_computation_us=dict(loom_difference=a[i],python=b[i],c=c[i]), ratios=dict(loom_to_python=a[i]/b[i],loom_to_c=a[i]/c[i],compiled_record_to_trial=rec[i]/bare[i],trial_O2_speed_ratio=bare[i]/o2[i],evaluator_to_compiled_record=ev[i]/rec[i]),difference_share=1-bare[i]/rec[i]))
print(json.dumps(out,indent=2))
