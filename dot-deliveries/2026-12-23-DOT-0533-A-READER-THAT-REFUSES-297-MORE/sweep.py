import pathlib,csv,lzma,json,hashlib,time,collections
from reader import read
p=pathlib.Path('work/compiler/m2/editions/E4/tests')
starts=[b+b'\n' for b in (p/'starts.jsonl').read_bytes().split(b'\n')[:-1]]
rows=list(csv.DictReader((p/'SET.tsv').open(),delimiter='\t'));docs={x['name']:b for x,b in zip(rows,starts)}
want={(r['name'],r['observer']):r for r in csv.DictReader((p/'expected.tsv').open(),delimiter='\t')}
assert len(docs)==552 and len(want)==1104
for row in rows:assert hashlib.sha256(docs[row['name']]).hexdigest()==row['sha256']
seen=set();cnt=collections.Counter();t=time.monotonic()
for name,obs,text in map(json.loads,lzma.open(p/'records.jsonl.xz','rt')):
 b=text.encode();w=want[name,obs]
 assert len(b)==int(w['bytes']) and hashlib.sha256(b).hexdigest()==w['sha256']
 assert (name,obs) not in seen;seen.add((name,obs))
 result,line,item=read(docs[name],b,obs);cnt[result]+=1
 print(json.dumps(dict(name=name,observer=obs,verdict=result,first_line=line,item=item,bytes=len(b),sha256=w['sha256']),ensure_ascii=False),flush=True)
assert seen==set(want)
import sys
print(dict(cnt),round(time.monotonic()-t,3),file=sys.stderr)
