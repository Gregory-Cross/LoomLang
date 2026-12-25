"""From the card scratch, run under 1 GiB virtual memory; read-only checks."""
from pathlib import Path
import hashlib,json,re
p=Path(__file__).resolve().parent.parent
m=dict(re.findall(r'^\| `([^`]+)` \| `([0-9a-f]{64})` \|',(p/'card.md').read_text(),re.M))
files=json.loads((p/'public-inputs.json').read_text())['files']; seen={}
for f in files:
 data=(p/'inputs'/f['path']).read_bytes()
 assert hashlib.sha256(data).hexdigest()==f['sha256']
 assert len(data)==f['bytes']
 seen[f['path']]=f['sha256']
assert all(seen[x]==h for x,h in m.items())
print(f'{len(m)}/{len(m)} listed hashes; {len(files)}/{len(files)} supplied files.')
for c in 'ABC':
 l=p/f'delivery/LETTER-{c}.md'; rp=p/f'reader-{c}/LETTER.md'; b=l.read_bytes()
 assert b==rp.read_bytes() and len(b.decode().split())<=120 and b.count(b'?')==1
 print(c,'words',len(b.decode().split()),'question marks',b.count(b'?'),'sha256',hashlib.sha256(b).hexdigest(),'exact packet match')
