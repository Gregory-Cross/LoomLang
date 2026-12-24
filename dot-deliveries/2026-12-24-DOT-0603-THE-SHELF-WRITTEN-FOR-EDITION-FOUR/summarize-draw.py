"""Seal compact replayable per-start digest rows and aggregate counts; no raw records."""
import json,collections,hashlib,pathlib,sys,math
scratch=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
def sha(b):return hashlib.sha256(b).hexdigest()
summary=[];issues=[]
for n in ('03','08','10','12'):
 p=scratch/f'drawn-{n}.log'
 ds=[json.loads(s)for s in (scratch/f'data/{n}-draw.jsonl').read_text().splitlines()]
 by={};errs=[]
 for l in p.open()if p.exists()else []:
  try:r=json.loads(l)
  except:errs.append(l.strip());continue
  i=r['i'];assert i not in by,(n,i);by[i]=r
  assert r['input_sha256']==sha(json.dumps(ds[i]['value'],sort_keys=True).encode())
  assert r['kind']==ds[i]['kind']
 # Use compact TSV ≤90KiB shards; all statuses, exact SHA and run identity.
 columns=['id','kind','input_sha256','comparable','same','old_status','old_start_sha256','old_record_sha256','old_bytes','old_wall_s','new_status','new_start_sha256','new_record_sha256','new_bytes','new_wall_s']
 rows=[]
 counts=collections.defaultdict(collections.Counter);wall=0;bytes_=0
 for i,r in sorted(by.items()):
  a,b=r['a'],r['b']
  k=r['kind'];c=counts[k];c['attempt']+=1;c['comparable']+=int(r['comparable']);c['same']+=int(r['same']);c['old:'+a['status']]+=1;c['new:'+b['status']]+=1
  wall+=a['wall_s']+b['wall_s'];bytes_+=a['bytes']+b['bytes']
  rows.append([i,k,r['input_sha256'],int(r['comparable']),int(r['same']),a['status'],a['start_sha256'],a['sha256'],a['bytes'],a['wall_s'],b['status'],b['start_sha256'],b['sha256'],b['bytes'],b['wall_s']])
  if not r['same']:issues.append({'job':n,'id':i,'kind':k,'comparable':r['comparable'],'status_pair':[a['status'],b['status']],'input_sha256':r['input_sha256']})
 for j in range(0,len(rows),150):
  q=out/f'DRAW-{n}-{j//150+1:02d}.tsv';q.write_text('\t'.join(columns)+'\n'+'\n'.join('\t'.join(map(str,row))for row in rows[j:j+150])+'\n')
  assert q.stat().st_size<90000
 allc=collections.Counter()
 for c in counts.values():allc.update(c)
 summary.append(dict(job=n,planned=len(ds),attempted=len(by),comparable=allc['comparable'],same=allc['same'],unique_planned=len(set(json.dumps(d['value'],sort_keys=True)for d in ds)),unique_attempted=len(set(r['input_sha256']for r in by.values())),by_kind={k:dict(v)for k,v in sorted(counts.items())},statuses=dict(allc),seconds=round(wall,3),bytes=bytes_,batch_errors=errs))
(out/'DRAW-SUMMARY.json').write_text(json.dumps(dict(panels=summary,issues=issues),indent=2)+'\n')
with (out/'DRAW-SUMMARY.md').open('w')as f:
 f.write('# Frozen actual drawn-input comparison (SOURCE)\n\n|Job|Planned|Pairs launched & recorded|Complete comparable|Exact equal answers|Distinct measured input values|Child seconds|Total bytes|\n|---|---:|---:|---:|---:|---:|---:|---:|\n')
 for s in summary:f.write(f"|{s['job']}|{s['planned']}|{s['attempted']}|{s['comparable']}|{s['same']}|{s['unique_attempted']}|{s['seconds']}|{s['bytes']}|\n")
 for s in summary:
  f.write(f"\n## {s['job']}\n|Recipe class|Attempted|Comparable|Equal|\n|---|---:|---:|---:|\n")
  for k,c in s['by_kind'].items():f.write(f"|{k}|{c['attempt']}|{c['comparable']}|{c['same']}|\n")
  if s['batch_errors']:f.write('Batch error markers: '+str(len(s['batch_errors']))+' (see summary JSON).\n')
 f.write('\nA draw class is the generation recipe, not a separately proved truth label; mutated-mod rows are not presumed logically false if another valid certificate survives. Repeated input values are reported rather than suggesting 1000 distinct graphs. Actual exact answer agreement is not a mathematical equivalence theorem; raw malformed forms outside typed host adapter are not covered. A cut or incomplete result is never counted as equivalent.\n')
 if issues:f.write('\nNon-comparable or differing rows: see summary JSON for input hash and status.\n')
