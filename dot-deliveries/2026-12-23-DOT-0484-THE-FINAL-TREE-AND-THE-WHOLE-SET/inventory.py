import pathlib,json,lzma,csv,hashlib,collections
q=pathlib.Path(__file__).resolve().parent.parent;d=q/'delivery';s=next((q/'inputs/cloud-deliveries').glob('*set-for-seven'))/'set';sha=lambda b:hashlib.sha256(b).hexdigest()
starts={};counts=collections.Counter()
for line in (s/'starts.jsonl').open('rb'):
 obj=json.loads(line);key=obj['start'];assert key not in starts;starts[key]=sha(line)
with (s/'expected.tsv').open() as f:
 exp={(r['name'],r['observer']):r for r in csv.DictReader(f,delimiter='\t')}
seen=set()
with lzma.open(s/'records.jsonl.xz','rt',encoding='utf8') as f:
 for line in f:
  name,observer,record=json.loads(line);key=name,observer;assert key not in seen;seen.add(key)
  b=record.encode('utf8');r=exp[key];assert len(b)==int(r['bytes']) and sha(b)==r['sha256'],key
  counts[r['exit']]+=1
assert seen==set(exp)=={(n,o) for n in starts for o in ('ordinary','linked-exact')}
with (d/'EXPECTED-INVENTORY.tsv').open('w') as f:
 wr=csv.writer(f,delimiter='\t',lineterminator='\n')
 wr.writerow(['name','document_sha256','observer','stored_exit','stored_bytes','stored_sha256','ref_status','ref_exit','ref_bytes','ref_sha256','ref_seconds','compiled_status','compiled_exit','compiled_bytes','compiled_sha256','compiled_seconds'])
 for (n,o),r in exp.items():wr.writerow([n,starts[n],o,r['exit'],r['bytes'],r['sha256'],'NOT RUN','','','','','NOT RUN','','','',''])
(d/'INVENTORY.json').write_text(json.dumps({'documents':len(starts),'stored_rows':len(exp),'archive_digest_matches':len(seen),'stored_exit_counts':dict(counts),'ref_actual':0,'compiled_actual':0},indent=2)+'\n')
