import pathlib,json,collections,hashlib
p=pathlib.Path(__file__).resolve().parent;rows=[]
for f in [p/'PILOT.jsonl',*sorted(p.glob('RUN-*.jsonl'))]:
 rows.extend(json.loads(x) for x in f.read_text().splitlines())
plan=json.loads((p/'PANEL.json').read_text())['seeds'];actual={x['seed'] for x in rows};assert len(actual)==len(rows) and actual<=set(plan)
counts=collections.Counter();build=collections.Counter();scheduled=0;bytes_total=[0,0];bad=[];dig=[hashlib.sha256(),hashlib.sha256()]
for x in rows:
 build[x['build']]+=1;scheduled+=x.get('scheduled',False);counts.update(x['counts']);
 if x.get('error'):bad.append({'seed':x['seed'],'error':x['error']})
 for o in x['details']:
  if 'bytes' in o:
   for j in range(2):bytes_total[j]+=o['bytes'][j];dig[j].update(o['sha256'][j].encode()+b'\n')
  if o['status']!='exact':bad.append({'seed':x['seed'],'scenario':o['scenario'],'observer':o['observer'],'status':o['status']})
print(json.dumps({'planned_programs':len(plan),'programs_seen':len(rows),'unlaunched_programs':sorted(set(plan)-actual),'builds':build,'scheduled_programs':scheduled,'offers_by_scenario_status':counts,'offers':sum(counts.values()),'bytes_per_arm':bytes_total,'ordered_run_digest_of_digests':[h.hexdigest() for h in dig],'nonexact_or_error':bad},indent=2))
