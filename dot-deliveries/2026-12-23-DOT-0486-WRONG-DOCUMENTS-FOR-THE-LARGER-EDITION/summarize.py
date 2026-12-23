import pathlib,json,hashlib,collections,csv,sys
import panel,supplement,reader
q=panel.q;d=panel.d
paths=[q/'work/RESULTS.jsonl',q/'work/SUPPLEMENT.jsonl']
rows=[json.loads(x) for p in paths for x in p.read_text().splitlines()]
gen=__import__('itertools').chain(panel.gen(),supplement.gen())
count=collections.Counter();groups=collections.Counter();diff=[]
for index,(r,(id,o,b)) in enumerate(zip(rows,gen,strict=True)):
 assert r['id']==id and r['observer']==o and r['doc_sha']==hashlib.sha256(b).hexdigest()
 pred=reader.classify(b,o);obs=r['observed'];equal=pred[0]==obs[0] and (pred[0]!='reported' or pred[1]==obs[1]);group='original' if id.startswith('original') else 'mutation' if id.startswith('mutation') else 'independent' if id.startswith('IR') else 'supplement' if id.startswith('S-') else 'walk'
 groups[group]+=1;count[group,r['pred'][0],obs[0]]+=1
 if not r['equal']:diff.append([id,o,r['pred'],obs,pred,equal])
 # per-run readable names/sha, no private record bodies. Grouped shards make review inspectable.
 row=[id,o,r['doc_sha'],r['pred'][0],r['pred'][1],obs[0],obs[1],r.get('exit',''),str(equal).lower()]
 out=d/f'VERDICTS-{index//500:02}.tsv'
 with out.open('w' if index%500==0 else 'a',newline='') as f:
  w=csv.writer(f,delimiter='\t',lineterminator='\n')
  if index%500==0:w.writerow(['id','observer','doc_sha256','R0_pred','R0_reason','observed','observed_reason','exit','R1_equal'])
  w.writerow(row)
summary=dict(groups=dict(groups),counts=[list(k)+[v] for k,v in sorted(count.items())],diff=diff,ledgers=[dict(name=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths])
(d/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
