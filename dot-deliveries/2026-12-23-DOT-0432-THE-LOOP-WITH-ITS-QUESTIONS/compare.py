import json,hashlib,collections,pathlib,model,sys
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False)
digest=lambda x:hashlib.sha256(canon(x).encode()).hexdigest()
p=pathlib.Path('.')
docs=[json.loads(l)for l in (p/'ALL-DOCUMENTS.jsonl').open()]
db=[json.loads(l)for l in (p/'PRIMARY-DIGESTS.jsonl').open()]
ind=[json.loads(l)for l in pathlib.Path(sys.argv[1]).open()]
assert len(docs)==len(db)==len(ind)==2909
counts=collections.Counter();bad=[];checks=[]
for d,r,s in zip(docs,db,ind):
 assert d['id']==r['id'] and digest(d)==r['input_sha']
 same=digest(s)==r['answer_sha']
 counts['draw' if d['id'].startswith('d') and d['id'][1:2].isdigit() else 'small']+=1
 checks.append(dict(id=d['id'],document=digest(d),lead=r['answer_sha'],reader=digest(s),equal=same))
 if not same:
  a=model.run(d)
  assert digest(a)==r['answer_sha']
  bad.append(dict(document=d,lead=a,reader=s))
print('total',len(checks),'matches',len(checks)-len(bad),'mismatches',len(bad),'groups',dict(counts))
(p/'COMPARISON.jsonl').write_text(''.join(canon(c)+'\n' for c in checks))
(p/'DIFFERENCES.json').write_text(json.dumps(bad,indent=2,ensure_ascii=False)+'\n')
