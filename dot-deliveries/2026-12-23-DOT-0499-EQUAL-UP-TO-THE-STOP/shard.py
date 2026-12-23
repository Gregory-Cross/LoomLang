"""Lossless public JSONL sharding; originals must already be public-safe summaries."""
from pathlib import Path
import hashlib,json,shutil
d=Path(__file__).resolve().parent
private=d.parent/'work'/'unsharded-public-summaries'
private.mkdir(exist_ok=True)
def facts(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'rows':b.count(b'\n')}
index={}
for stem in ('runs','corrected'):
 src=d/(stem+'.jsonl')
 raw=src.read_bytes()
 assert raw.endswith(b'\n')
 (private/src.name).write_bytes(raw)
 shards=[]; chunk=bytearray()
 def flush():
  if not chunk:return
  path=d/(stem+f'-{len(shards)+1:03}.jsonl')
  path.write_bytes(chunk)
  shards.append({'path':path.name,**facts(chunk)})
  chunk.clear()
 for line in raw.splitlines(keepends=True):
  assert len(line)<=100000 and line.endswith(b'\n')
  json.loads(line)
  if len(chunk)+len(line)>100000:flush()
  chunk.extend(line)
 flush()
 joined=b''.join((d/s['path']).read_bytes() for s in shards)
 assert joined==raw
 assert sum(s['rows'] for s in shards)==facts(raw)['rows']
 index[src.name]={**facts(raw),'shards':shards,'concatenation_byte_equal':True}
 src.unlink()
(d/'JSONL-SHARDS.json').write_text(json.dumps(index,indent=2)+'\n')
