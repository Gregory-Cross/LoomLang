import pathlib,json,time,hashlib,collections
from encode import head,line,wire
from decode import readhead,decode
P=pathlib.Path('q0411');out=P/'delivery'
paths=[(f,f.with_name(f.name.rsplit('-',1)[0]+'.json'))for f in sorted((P/'native-distinct').glob('*-ordinary.jsonl'))]
paths += [(f,f.with_name(f.name.removesuffix('-linked-exact.jsonl')+'.json'))for f in sorted((P/'native-distinct').glob('*-linked-exact.jsonl'))]
a=next((P/'inputs/dot-deliveries').glob('*0302*/evaluator'))
# separately measured directly bound corpus only in original
table=[]
for f,s in paths:
 if s is not None and not s.exists():raise ValueError(s.name)
 b=f.read_bytes();h=head(s.read_bytes()if s else None);hb=wire(h);hh=readhead(hb)
 members=collections.Counter();enc=dec=0;sz=len(hb);k=0;last=None
 for raw in b.splitlines(keepends=True):
  t=time.monotonic();c=line(raw,h);enc+=time.monotonic()-t
  t=time.monotonic();back=decode(c,hh);dec+=time.monotonic()-t
  assert back==raw
  sz+=len(c);k+=1;obj=json.loads(raw)
  for name,v in obj.items():members[name]+=len(json.dumps(name,ensure_ascii=False,separators=(',',':')).encode())+1+len(json.dumps(v,ensure_ascii=False,separators=(',',':')).encode())
  last=(c,obj.get('kind'))
 if f.name=='add-ordinary.jsonl':
  (out/'READER-HEAD.jsonl').write_bytes(hb);(out/'READER-LINE.jsonl').write_bytes(last[0])
 table.append(dict(name=f.name,raw_bytes=len(b),short_bytes=sz,head_bytes=len(hb),lines=k,encode_s=enc,decode_and_canonical_check_s=dec,member_bytes=dict(members),wrapper_bytes=len(b)-sum(members.values()),sha256=hashlib.sha256(b).hexdigest(),last=last[1]))
 print(json.dumps(table[-1],ensure_ascii=False),flush=True)
