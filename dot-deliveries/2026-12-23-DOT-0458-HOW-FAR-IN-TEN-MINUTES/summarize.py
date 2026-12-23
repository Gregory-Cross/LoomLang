import pathlib,json,csv
d=pathlib.Path(__file__).resolve().parent
def rows(name):return [json.loads(x) for x in (d/(name+'.jsonl')).read_text().splitlines()] if (d/(name+'.jsonl')).exists() else []
def tab(name,rr):
 with (d/name).open('w')as o:
  w=csv.DictWriter(o,fieldnames=['case','arm','observer','status','seconds','rss_KiB','bytes','lines','sha256','live_closed','W_model','C_model','events_model','build_seconds','note'],delimiter='\t');w.writeheader()
  for r in rr:
   for arm in ('compiled','ref'):
    if arm not in r:continue
    x=r[arm];p=(x.get('projection')or{}).get('projection',{})
    status='TIMEOUT' if x['timed_out']else ('EXIT'+str(x['exit']) if x['exit'] else 'STOP '+str(p['stop']) if 'stop'in p else 'RETURN '+str(p['result'])[:50] if 'result'in p else 'TERMINAL (not decoded)' if x['terminal'] else 'DISCARD' if r['arm']=='discard' else 'NO TERMINAL')
    w.writerow(dict(case=r['name'],arm=arm+'-'+r['arm'],observer=r['observer'],status=status,seconds=round(x['elapsed'],4),rss_KiB=x['rss_kib'],bytes=x['bytes'],lines=x['lines'],sha256=x['sha256'],live_closed=x.get('live_closed'),W_model=r.get('W'),C_model=r.get('C'),events_model=r.get('events'),build_seconds=r.get('build_seconds'),note=x.get('stderr','')))
runs=[]
for n in ['COMPILED','REFERENCE','TERMINALS','EXTRAS','FRONTIER','STACK','STACK-BOUNDARY','CONSTANTS','FACTOR','PROFILE','DISCARD','LINKED']:
 runs.extend(rows(n))
tab('TABLE.tsv',runs)
ref={r['name']:r['ref']for r in rows('REFERENCE')}
native={r['name']:r['compiled']for r in rows('COMPILED')}
repeat={r['name']:r['compiled']for r in rows('TERMINALS')}
for name,c in native.items():
 e=ref.get(name,{})
 q=repeat.get(name,{});p=(q.get('projection')or{}).get('projection',{})
 print(name,round(c['elapsed'],3),c['bytes'],round(e.get('elapsed',0),3),e.get('bytes'), 'MATCH' if e.get('sha256')==c['sha256'] and e.get('exit')==0 else 'REF CAP' if e.get('timed_out') else 'DIFF' if e else 'REF NOT RUN',str(p)[:120])
