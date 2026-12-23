from pathlib import Path
import json,hashlib
p=Path(__file__).resolve().parent;q=p.parent;s=p/'second-set';rows=[];seen=set()
for n in ('0487','0492','0497'):
 t=next((q/'inputs/dot-deliveries').glob('*'+n+'*'))/'second-set'
 for r in map(json.loads,(t/'expected.jsonl').read_text().splitlines()):
  f=t/'documents'/f"{r['name']}.json";raw=f.read_bytes();dig=hashlib.sha256(raw).hexdigest();assert dig==r['document']
  if dig in seen:continue
  seen.add(dig);name=n+'-'+r['name'];(s/'documents'/f'{name}.json').write_bytes(raw)
  rows.append(dict(name=name,document_sha256=dig,reason=f'Prior card {n} exact-wire witness {r["name"]}; retain bound previous coverage.',answers=r['answers'],mode='wire'))
(s/'prior-wire.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
print(len(rows),'unique prior byte-bound documents')
