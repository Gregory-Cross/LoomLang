"""Reproduce numeric tables from the completed scratch measurement logs."""
from pathlib import Path
from statistics import median
import collections, csv,json,sys
W=Path(sys.argv[1]);O=Path(sys.argv[2]);O.mkdir(exist_ok=True)
g={r['id']:r for r in map(json.loads,(W/'GATE.jsonl').read_text().splitlines())}
assert len(g)==20 and all(r['agree'] for r in g.values())
tr={r['id']:r for r in map(json.loads,(W/'TRIAL-GATE.jsonl').read_text().splitlines())}
allr=[r for r in map(json.loads,(W/'TIMES.jsonl').read_text().splitlines())]
R=collections.defaultdict(list)
for r in allr:
 if 'seconds' in r:R[r['id'],r['variant'],r['sink']].append(r)
def md(rs,k='seconds'):return median(r[k] for r in rs)
def ms(x):return f'{1000*x:.3f}'
F=['chain','wide','live','equal','deep']
ids=[id for f in F for id in sorted([a for a in g if a.startswith(f+'-')],key=lambda id:int(id.rsplit('-',1)[-1]))]
tab=[];rows=[]
for id in ids:
 e=g[id]['inspection'];r=[a for a in R[id,'normal','file'] if a['repeat']<5];assert len(r)==5 and all(a['healthy'] and a['agree'] for a in r)
 w,c=e['pair'];b=r[0]['bytes'];times=[a['seconds'] for a in r];m=median(times);rss=max(a['rss_KiB'] for a in r)
 row=dict(id=id,events=e['events'],W=w,C=c,bytes=b,wall_median_ms=1000*m,wall_min_ms=1000*min(times),wall_max_ms=1000*max(times),peak_rss_KiB=rss,us_per_event=m*1e6/e['events'],us_per_work=m*1e6/w,ns_per_byte=m*1e9/b,user_sys_median_ms=1000*median(a['user']+a['sys'] for a in r))
 rows.append(row)
 tab.append(f"| {id} | {e['events']} | {w} | {c} | {b:,} | {ms(m)} | {ms(min(times))}–{ms(max(times))} | {rss:,} | {row['us_per_event']:.2f} |")
with (O/'MEASUREMENTS.tsv').open('w') as f:
 dw=csv.DictWriter(f,fieldnames=rows[0].keys(),delimiter='\t');dw.writeheader();dw.writerows(rows)
(O/'TABLE.md').write_text('# SOURCE — five ordinary Linux file timings per size\n\n| Family-size | Paid events | W | C | Bytes | Median ms | Min–max ms | Peak KiB | µs/paid |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|\n'+'\n'.join(tab)+'\n')
grows=[]
for f in F:
 y=[a for a in rows if a['id'].startswith(f+'-')]
 for a,b in zip(y,y[1:]):
  grows.append(dict(family=f,from_id=a['id'],to_id=b['id'],event_ratio=b['events']/a['events'],work_ratio=b['W']/a['W'],byte_ratio=b['bytes']/a['bytes'],wall_ratio=b['wall_median_ms']/a['wall_median_ms'],cpu_ratio=b['user_sys_median_ms']/a['user_sys_median_ms'],rss_ratio=b['peak_rss_KiB']/a['peak_rss_KiB']))
with (O/'GROWTH.tsv').open('w') as f:
 dw=csv.DictWriter(f,fieldnames=grows[0].keys(),delimiter='\t');dw.writeheader();dw.writerows(grows)
lines=['# SOURCE / INFERENCE — bulk-string scratch trial','', '| Size | Unmodified median ms | Trial median ms | Change (positive saves) | Trial min–max ms | Paired largest median saving | Paired saving range |','|---|---:|---:|---:|---:|---:|---:|']
for id in ids:
 a=[r for r in R[id,'normal','file'] if r['repeat']<5];b=[r for r in R[id,'trial','file'] if r['repeat']<5]
 if len(b)!=5:continue
 assert tr[id]['agree'] and all(x['healthy'] and x['agree'] for x in b)
 c={r['repeat']:r for r in R[id,'normal','file'] if r['repeat']>=10}
 d={r['repeat']:r for r in R[id,'trial','file'] if r['repeat']>=10}
 assert set(c)==set(d)
 ratios=[100*(1-d[i]['seconds']/c[i]['seconds']) for i in c]
 paired=f'{median(ratios):+.1f}%' if ratios else '—'
 ran=f'{min(ratios):+.1f}…{max(ratios):+.1f}%' if ratios else '—'
 lines.append(f"| {id} | {ms(md(a))} | {ms(md(b))} | {100*(1-md(b)/md(a)):+.1f}% | {ms(min(x['seconds'] for x in b))}–{ms(max(x['seconds'] for x in b))} | {paired} | {ran} |")
(O/'TRIAL-TABLE.md').write_text('\n'.join(lines)+'\n')
# Profile table and selected top sample shares; whole function lists separately delivered.
lines=['# SOURCE — gprof overhead and sampling adequacy','', '| Largest program | Sink | Runs | Normal median ms | Profile median ms | Wall overhead ratio | Sample seconds | Highest sampled symbols (self) |','|---|---|---:|---:|---:|---:|---:|---|']
import re
for f in F:
 id=[x for x in ids if x.startswith(f+'-')][-1]
 for sink in ('file','null'):
  norm=[r for r in R[id,'normal',sink] if r['repeat']<5];pg=R[id,'pg',sink]
  assert pg and all(x['healthy'] for x in pg)
  path=W/id/'pg'/f'gprof-{sink}-aggregate.txt'
  if not path.exists():path=W/id/'pg'/f'gprof-{sink}-0.txt'
  text=path.read_text()
  # restrict to flat profile; first blank line after data is followed by explanation/graph
  flat=text.split('Call graph')[0]
  data=[]
  for row in flat.splitlines():
   m=re.match(r'^\s*([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+(.*)$',row)
   if m:
    pct,cum,ss,tail=m.groups()
    data.append((float(pct),float(cum),float(ss),tail.split()[-1] if tail else '?'))
  samples=max((x[1] for x in data),default=0)
  top=', '.join(f'{x[3]} {x[0]:.0f}%' for x in data if x[2]>0)
  lines.append(f"| {id} | {sink} | {len(pg)} | {ms(md(norm))} | {ms(md(pg))} | {md(pg)/md(norm):.2f}× | {samples:.2f} | {top or 'NONE — no sampled time'} |")
(O/'GPROF-TABLE.md').write_text('\n'.join(lines)+'\n')
print('20 gates and',sum(len([a for a in R[i,"normal","file"] if a['repeat']<5]) for i in ids),'unmodified file timings. Trial gates',sum(a['agree'] for a in tr.values()),'of',len(tr),'total logged timing records',len(allr))
