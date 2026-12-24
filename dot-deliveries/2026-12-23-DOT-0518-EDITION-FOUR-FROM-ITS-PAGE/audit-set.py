#!/usr/bin/env python3
import pathlib,json,hashlib,csv,lzma,sys
p=pathlib.Path(sys.argv[1])
assert all(hashlib.sha256((p / n).read_bytes()).hexdigest()==h for h,n in (l.split() for l in (p/'SHA256SUMS').read_text().splitlines()))
exp={(r['name'],r['observer']):(int(r['exit']),int(r['bytes']),r['sha256']) for r in csv.DictReader((p/'expected.tsv').open(),delimiter='\t')}
docs=list((p/'starts.jsonl').open('rb')); rows=list(csv.DictReader((p/'SET.tsv').open(),delimiter='\t'))
assert len(docs)==len(rows) and all(hashlib.sha256(d).hexdigest()==r['sha256'] and json.loads(d)['start']==r['name'] for d,r in zip(docs,rows))
seen=set()
for l in lzma.open(p/'records.jsonl.xz','rt'):
 n,o,t=json.loads(l); k=(n,o); b=t.encode(); want=exp[k]
 assert k not in seen and len(b)==want[1] and hashlib.sha256(b).hexdigest()==want[2]
 seen.add(k)
assert seen==set(exp)
print('verified files, docs, stored records',len(docs),len(exp),sum(r['set']=='small' for r in rows))
