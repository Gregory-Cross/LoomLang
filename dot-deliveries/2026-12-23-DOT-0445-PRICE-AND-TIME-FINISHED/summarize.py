import csv,json,statistics,collections
from pathlib import Path
q=Path('q0445');d=q/'delivery'
prev=next((q/'inputs/dot-deliveries').glob('*0439*'))
rows=[json.loads(x) for x in (d/'RUNS.jsonl').read_text().splitlines()]
p={x['name']:(int(x['W_if_expected_route']),int(x['C_if_expected_route'])) for x in csv.DictReader((prev/'CONDITIONAL-PRICES.tsv').open(),delimiter='\t')}
expected=json.loads((d/'INDEX.json').read_text()); assert len(expected)==88
groups=collections.defaultdict(list)
for x in rows: groups[x['name']].append(x)
out=[]
for e in expected:
 a=groups[e['name']];assert sorted(x['rep'] for x in a)==[1,2,3]
 assert all(x['sha256']==e['sha256'] for x in a)
 statuses=[x['status'] for x in a]; complete=statuses==['COMPLETE']*3
 same_digest=len({x['sha_out'] for x in a})==1
 pair=p[e['name']]
 match=complete and all((x['W'],x['C'])==pair for x in a)
 def med(x):return statistics.median(x)
 out.append(dict(name=e['name'],family=e['family'],size=e['n'],input_bytes=e['bytes'],input_sha256=e['sha256'],statuses='/'.join(statuses),expected_W=pair[0],expected_C=pair[1],W=a[0]['W'] if complete else '',C=a[0]['C'] if complete else '',w_c_match=str(match) if complete else 'NOT APPLICABLE',same_stdout_sha=str(same_digest),median_wall_s=med([x['seconds'] for x in a]) if complete else '',median_cpu_s=med([x['child_user_s']+x['child_sys_s'] for x in a]) if complete else '',median_first_byte_s=med([x['first_byte_s'] for x in a]) if complete else '',median_rss_kib=med([x['rss_kib'] for x in a]) if complete else '',bytes_out=a[0]['bytes_out'],stdout_sha=a[0]['sha_out'],max_child_wall_s=max(x['seconds'] for x in a),stderr_head=a[0]['stderr_head'].strip()))
with (d/'MEDIANS.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=out[0],delimiter='\t');w.writeheader();w.writerows(out)
# All original starts retained on merged ledger, but baseline medians not fabricated.
prior=list(csv.DictReader((prev/'RESULTS.tsv').open(),delimiter='\t'))
medians={x['name']:x for x in out}
with (d/'FULL-LEDGER.tsv').open('w') as f:
 w=csv.writer(f,delimiter='\t');w.writerow(['name','family','prior_status','new_status','new_reps','new_median_wall_s','old_single_wall_s','reason'])
 for x in prior:
  m=medians.get(x['name']);reason='unchanged prior row'
  if m:reason='all three same record digest; measured complete' if m['w_c_match']=='True' else 'tool error; not admitted, no projection'
  elif x['status']=='NOT RUN':reason='decimal grant scaling excluded by card'
  w.writerow([x['name'],x['family'],x['status'],m['statuses'] if m else 'NOT RUN',3 if m else 0,m['median_wall_s'] if m else '',x['seconds'] if x['status']!='NOT RUN' else '',reason])
 print('old',collections.Counter(x['status'] for x in prior))
print('new',collections.Counter(x['status'] for x in rows),'all repeats same sha',sum(x['same_stdout_sha']=='True' for x in out),'price matches',sum(x['w_c_match']=='True' for x in out),'total wall',sum(x['seconds'] for x in rows))
