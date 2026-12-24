from pathlib import Path
import json
from measure import PANEL,pi
HERE=Path(__file__).resolve().parent
def load(f):
 return list(map(json.loads,f.read_text().splitlines())) if f.exists() else []
rows={}
for pattern in ('FIRST.jsonl','PACKED-*.jsonl','TRIAL-*.jsonl'):
 for f in sorted(HERE.glob(pattern)):
  for r in load(f):rows[r['id']]=r
print('arm\tN\texpected\tstatus\tW\tC\tbytes\tseconds\tresult')
for arm,ns in PANEL.items():
 for n in ns:
  r=rows.get(f'{arm}-{n}',{});e=pi(n)
  ok=r.get('complete') and r.get('expected')==e and str(r.get('result'))==str(e)
  status='PASS' if ok else r.get('reason') or 'NOT RUN'
  w,c=r.get('paid',[None,None]);print(arm,n,e,status,w if ok else '-',c if ok else '-',r.get('bytes','-'),r.get('seconds','-'),r.get('result','-'),sep='\t')
print('fault\tstatus\tactual\texpected')
for r in load(HERE/'FAULTS.jsonl'):
 print(r['id'],'PASS' if r.get('match') else r.get('reason') or 'wrong',r.get('result'),r.get('expected'),sep='\t')
