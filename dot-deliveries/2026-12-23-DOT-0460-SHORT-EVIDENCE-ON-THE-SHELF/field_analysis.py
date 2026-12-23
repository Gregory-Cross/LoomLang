import json,pathlib,base64,lzma,tarfile,io,collections,hashlib,resource
from codec import dump
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
Q=pathlib.Path(__file__).resolve().parent.parent;A=next((Q/'inputs/dot-deliveries').glob('*0426*'));m=json.loads((A/'SAMPLE-ARCHIVE.json').read_bytes())
tar=lzma.decompress(base64.b64decode(b''.join((A/p['path']).read_bytes() for p in m['parts'])))
assert hashlib.sha256(tar).hexdigest()==m['tar_sha256']
c=collections.defaultdict(lambda:[0,0,0,0])
def add(rows):
 prev={}
 for x in rows:
  for k,v in x.items():
   b=dump(v);p=c[k];p[0]+=len(b)-1;p[2]+=1
   if k in prev and dump(prev[k])==b:p[1]+=len(b)-1;p[3]+=1
  prev=x
with tarfile.open(fileobj=io.BytesIO(tar)) as t:
 for r in m['members']:
  if not r['key'].startswith('larger-'):continue
  b=t.extractfile(r['path']).read();assert hashlib.sha256(b).hexdigest()==r['sha256'];add(map(json.loads,b.splitlines()))
with (Q/'delivery/FIELDS.tsv').open('w')as f:
 f.write('field\tvalue_bytes\tequal_adjacent_value_bytes\toccurrences\tequal_occurrences\n')
 for k,p in sorted(c.items(),key=lambda x:-x[1][1]):f.write(k+'\t'+'\t'.join(map(str,p))+'\n')
