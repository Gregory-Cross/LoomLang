from pathlib import Path
import json,collections
m=Path(__file__).parent;rows=[]
for f in ('control-r4.jsonl','grid-correct.jsonl','frontier.jsonl'):
 for l in (m/f).read_text().splitlines():rows.append(json.loads(l))
groups=collections.defaultdict(dict)
for r in rows:groups[r['id']][r['arm']]=r
fmt=lambda x: f'{x:,}' if isinstance(x,int) else str(x)
lines=['# Actual Linux evaluator measurements','',
 'Ordinary observer, equal input data and paired grant per case. W,C are exact committed totals, bytes are entire streamed record, resident memory is child process peak reported by Linux wait4 (KiB), not logical Loom cells. Wall is per child, excludes wait for shared slot; streaming/check overhead included. A non-completed run retains prefix totals only and is not a measured result.',
 '',
 '|Case|Expected|E3 W/C|E4 W/C|E3 bytes|E4 bytes|E3/E4 RSS KiB|E3/E4 s|Status|',
 '|---|---|---:|---:|---:|---:|---:|---:|---|']
pairs=[]
for i,g in groups.items():
 if set(g)!={'E3','E4'}:continue
 a,b=g['E3'],g['E4']
 w=lambda x:'/'.join(map(fmt,x['paid'])) if x['complete'] else 'prefix '+ '/'.join(map(fmt,x['paid']))
 ok=a['matches_expected'] and b['matches_expected']
 if ok:pairs.append((a,b))
 lines.append('|'+ '|'.join(map(str,[i,'yes' if a['expect_yes'] else 'no',w(a),w(b),fmt(a['record_bytes']),fmt(b['record_bytes']),f"{fmt(a['peak_rss_kib'])}/{fmt(b['peak_rss_kib'])}",f"{a['elapsed_child']}/{b['elapsed_child']}",'PASS' if ok else str(a['reason'])+' / '+str(b['reason'])]))+'|')
n=len(pairs);lowerw=sum(b['paid'][0]<a['paid'][0] for a,b in pairs);lowerc=sum(b['paid'][1]<a['paid'][1] for a,b in pairs);lowerb=sum(b['record_bytes']<a['record_bytes'] for a,b in pairs);lowerrss=sum(b['peak_rss_kib']<a['peak_rss_kib'] for a,b in pairs)
lines += ['',f'Complete matched expected pairs: {n}. E4 lower W in {lowerw}/{n}, C in {lowerc}/{n}, bytes in {lowerb}/{n}, physical RSS in {lowerrss}/{n}.', 'A one-shot wall/RSS observation is not a statistical speed or memory ranking. No bound on maximum possible width is claimed.']
(m/'TABLE.md').write_text('\n'.join(lines)+'\n')
print(n,lowerw,lowerc,lowerb,lowerrss)
