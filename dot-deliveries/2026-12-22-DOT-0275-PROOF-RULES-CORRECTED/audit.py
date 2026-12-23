from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent
base=p.parent
mi=json.loads((base/'public-inputs.json').read_text())
assert len(mi['files'])==17
for row in mi['files']:
    q=base/'inputs'/row['path']
    assert hashlib.sha256(q.read_bytes()).hexdigest()==row['sha256']
(p/'INPUT_BINDINGS.json').write_bytes((base/'public-inputs.json').read_bytes())
print('17 SHA-256 public inputs rechecked')
