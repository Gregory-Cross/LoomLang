from pathlib import Path
import json
HERE=Path(__file__).resolve().parent
arms=('packed','old0591','plain','reader')
rows={}
# R0/R1 refusal rows preserved; only R2 own runs enter comparison.
for f in sorted(HERE.glob('RUN-*.jsonl')):
 if f.name=='RUN-PLAIN-R1-SMALL.jsonl':continue
 for r in map(json.loads,f.read_text().splitlines()):
  if f.name=='RUN-FIRST.jsonl' and r['arm']=='plain':continue
  rows[r['arm'],r['id']]=r
def ok(r):return r.get('complete') and r.get('match')
print('case\tfamily\tL\tR\tE\texpected\tarm\tstatus\tW\tC\tlines\tbytes\tseconds\tstart_bytes\tbest_E3_by_W')
for c in map(json.loads,(HERE/'PANEL.jsonl').read_text().splitlines()):
 x=c['id'];e3=[(rows[a,x]['paid'][0],a) for a in ('plain','reader') if ok(rows.get((a,x),{}))]
 best=min(e3)[1] if len(e3)==2 else ('only '+e3[0][1] if e3 else '-')
 for arm in arms:
  r=rows.get((arm,x),{});match=ok(r)
  status='PASS' if match else r.get('reason') or ('wrong result' if r else 'NOT RUN')
  w,k=r.get('paid',[None,None])
  print(x,c['family'],c['l'],c['r'],sum(map(len,c['rows'])),c['expected'],arm,status,w if match else '-',k if match else '-',r.get('lines','-'),r.get('bytes','-'),r.get('seconds','-'),r.get('start_bytes','-'),best,sep='\t')
