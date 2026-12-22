import json,hashlib
from pathlib import Path
here=Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
index={}
for prefix in ('A','B'):
 p=here/(prefix+'.jsonl');raw=p.read_bytes();lines=raw.splitlines(keepends=True);parts=[];block=b'';count=0;first=1
 def save():
  global count,first,block
  q=here/f'{prefix}-{len(parts)+1:02}.jsonl';q.write_bytes(block)
  parts.append(dict(path=q.name,bytes=len(block),sha256=sha(block),first_line=first,last_line=first+count-1))
  first+=count;count=0;block=b''
 for line in lines:
  assert len(line)<=200000
  if block and len(block)+len(line)>200000:save()
  count+=1;block+=line
 if block:save()
 assert b''.join((here/r['path']).read_bytes() for r in parts)==raw
 index[prefix]={'original_bytes':len(raw),'original_sha256':sha(raw),'lines':len(lines),'shards':parts}
 p.unlink()
(here/'TRACE-INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
