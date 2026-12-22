"""Check pinned public sources and create diagram stem aliases in a caller's fresh scratch."""
import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]); out=Path(__file__).resolve().parent
for row in json.loads((out/'INPUT_BINDINGS.json').read_text()):
 f=p/Path(row['path']).name
 b=f.read_bytes()
 assert hashlib.sha256(b).hexdigest()==row['sha256']
 a=f.with_suffix('')
 if a.exists(): assert a.read_bytes()==b
 else: a.write_bytes(b)
