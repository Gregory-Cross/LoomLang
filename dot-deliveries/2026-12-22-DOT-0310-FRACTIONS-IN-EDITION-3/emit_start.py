"""Reconstruct one frozen complete exact-grant or control start byte-for-byte."""
from library import *
import hashlib,sys,json
if len(sys.argv)!=2:raise SystemExit('usage: emit_start.py KEY')
rows=[json.loads(s) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for s in p.read_text().splitlines()]
rows += [json.loads(s) for s in (D/'CONTROL-PREDICTIONS.jsonl').read_text().splitlines()]
r=next(r for r in rows if r['key']==sys.argv[1])
grant=r.get('grant',[r['W'],r['C']] if 'W' in r else None)
doc=json.loads((D/'PROGRAM.json').read_bytes());b=encode(make_start(doc,r['op'],unpack(r['payload']),*grant,r['key']))
assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
sys.stdout.buffer.write(b)
