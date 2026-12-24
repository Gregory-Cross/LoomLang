"""Repackage unchanged JSON values compactly when pretty text exceeds delivery file limit."""
from pathlib import Path
import json,hashlib,sys
p=Path(sys.argv[1])/'delivery';o=p/'original-format';o.mkdir(exist_ok=True)
rows=[]
for k in ('10','12'):
 f=p/'programs'/f'{k}.json';raw=f.read_bytes();val=json.loads(raw);compact=(json.dumps(val,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert json.loads(compact)==val and len(compact)<90000
 shards=[]
 for i in range(0,len(raw),70000):
  # all these JSON files ASCII because program templates use ASCII string labels.
  b=raw[i:i+70000];b.decode('utf-8');g=o/f'{k}.pretty.part-{i//70000+1}.txt';g.write_bytes(b);shards.append(g.name)
 f.write_bytes(compact)
 rows.append(dict(program=k,old_sha=hashlib.sha256(raw).hexdigest(),new_sha=hashlib.sha256(compact).hexdigest(),parts=shards,old_bytes=len(raw),new_bytes=len(compact),parsed_equal=True))
(p/'FORMATTING.json').write_text(json.dumps(rows,indent=2)+'\n')
