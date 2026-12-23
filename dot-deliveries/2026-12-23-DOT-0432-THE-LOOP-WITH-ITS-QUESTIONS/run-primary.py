import model,json,pathlib,hashlib,collections,copy
p=pathlib.Path('.')
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
draws=[json.loads(l)for l in (p/'DRAWS.jsonl').open()]
controls=json.loads((p/'CONTROLS.json').read_text())
data=[]
for d0 in controls:
 d=dict(d0,grant=[10000,10000]);r=model.run(d);W=10000-r['remaining'][0];C=10000-r['remaining'][1]
 # exhaustive rectangle incl exact full price; failure paid total included; one-over extension
 for w in range(W+2):
  for c in range(C+2):data.append(dict(d0,grant=[w,c],id=f"{d0['id']}-{w}-{c}"))
 # all priced site/visit boundaries at funded grant
 for ev in r['events']:
  for edge in ('before','hold','commit'):
   data.append(dict(d0,grant=[W,C],id=f"{d0['id']}-{ev['site']}-{ev['visit']}-{edge}",stop=[ev['site'],ev['visit'],edge],select=[ev['site'],ev['visit']]))
docs=draws+data
(p/'ALL-DOCUMENTS.jsonl').write_text(''.join(canon(d)+'\n' for d in docs))
counts=collections.Counter();rows=0;evs=0
with (p/'PRIMARY-DIGESTS.jsonl').open('w') as out:
 for d in docs:
  r=model.run(d);counts[r['end']]+=1;evs+=len(r['events']);rows+=1
  print(canon(dict(id=d['id'],input_sha=digest(d),answer_sha=digest(r),answer=r if d['id'].startswith(tuple(c['id'] for c in controls)) and len(r['events'])<=20 else None)),file=out)
print('draws',len(draws),'controls',len(data),'total',rows,'events',evs,'ends',dict(counts))
