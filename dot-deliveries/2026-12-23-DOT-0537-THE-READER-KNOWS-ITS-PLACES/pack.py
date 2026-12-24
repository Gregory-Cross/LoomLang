import json,pathlib,hashlib
p=pathlib.Path('delivery')
def pack(name,f):
 a=bytearray();n=1
 for l in pathlib.Path(f).open():
  b=(json.dumps(json.loads(l),ensure_ascii=False,separators=(',',':'))+'\n').encode()
  if len(a)+len(b)>85000:(p/f'{name}-{n:02}.jsonl').write_bytes(a);a=bytearray();n+=1
  a.extend(b)
 if a:(p/f'{name}-{n:02}.jsonl').write_bytes(a)
for k,v in [('HEALTHY','healthy-second.jsonl'),('MUTATIONS','mutations-second.jsonl'),('NAMES','names-final.jsonl')]:pack(k,v)
d=json.loads(pathlib.Path('public-inputs.json').read_text());xs=d.pop('files');parts=[]
for i in range(0,len(xs),200):
 f=p/f'INPUT_BINDINGS-{i//200+1}.json';f.write_text(json.dumps(xs[i:i+200],indent=2)+'\n');b=f.read_bytes();parts.append(dict(path=f.name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),files=len(xs[i:i+200])))
d.update(count=len(xs),parts=parts);(p/'INPUT_BINDINGS.json').write_text(json.dumps(d,indent=2)+'\n')
