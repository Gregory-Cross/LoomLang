import pathlib,json,hashlib
p=pathlib.Path('delivery')
def pack(name,fromfile):
 n=1;ch=bytearray()
 for l in pathlib.Path(fromfile).open():
  d=json.loads(l);b=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
  if len(ch)+len(b)>85000:(p/f'{name}-{n:02}.jsonl').write_bytes(ch);n+=1;ch=bytearray()
  ch.extend(b)
 if ch:(p/f'{name}-{n:02}.jsonl').write_bytes(ch)
for k,v in [('INITIAL','initial-private.jsonl'),('ADMISSION','second-private.jsonl'),('FINAL','third-private.jsonl'),('MUTATIONS','mutations-private.jsonl'),('ADVERSARY','adversary-private.jsonl')]:
 if pathlib.Path(v).exists():pack(k,v)
# input bindings shards
d=json.loads(pathlib.Path('public-inputs.json').read_text());xs=d.pop('files');parts=[]
for i in range(0,len(xs),200):
 f=p/f'INPUT_BINDINGS-{i//200+1}.json';f.write_text(json.dumps(xs[i:i+200],indent=2)+'\n');b=f.read_bytes();parts.append(dict(path=f.name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),files=len(xs[i:i+200])))
d.update(count=len(xs),parts=parts);(p/'INPUT_BINDINGS.json').write_text(json.dumps(d,indent=2)+'\n')
