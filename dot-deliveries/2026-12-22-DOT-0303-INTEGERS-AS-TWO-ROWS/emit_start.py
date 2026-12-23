"""Emit one frozen full JSON start as exact bytes; no test or build."""
import hashlib,json,sys
from pathlib import Path
from library import make_start,encode
D=Path(__file__).resolve().parent
if len(sys.argv)!=2:raise SystemExit('usage: emit_start.py KEY')
key=sys.argv[1]
doc=json.loads((D/'PROGRAM.json').read_bytes())
# A linked control reuses the exact same start bytes as its ordinary key.
rows=[json.loads(x) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for x in p.read_text().splitlines()]
rows += [json.loads(x) for x in (D/'CONTROL-PREDICTIONS.jsonl').read_text().splitlines()]
r=next(x for x in rows if x['key']==key)
grant=r.get('grant',[r['W'],r['C']] if 'W' in r else None)
b=encode(make_start(doc,r['op'],r['args'],*grant,key))
assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
sys.stdout.buffer.write(b)
