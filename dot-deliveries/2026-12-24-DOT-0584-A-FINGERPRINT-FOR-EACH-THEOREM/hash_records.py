"""Read Fingerprint.lean stream; print deterministic human-readable pins."""
import sys, json, hashlib
recs={}
roots=set()
for line in sys.stdin:
 if line.startswith('REC '):
  key,body,d=json.loads(line[4:]);assert key not in recs
  recs[key]=(hashlib.sha256(body.encode()).hexdigest(),d)
 elif line.startswith('ROOT '):
  name,k,ks=json.loads(line[5:]);assert name not in roots and k in ks and ks==sorted(set(ks))
  roots.add(name)
  h=hashlib.sha256(b'loom-theorem-deps-v1\0')
  for s in [k,*ks]:
   b=s.encode();h.update(str(len(b)).encode()+b':'+b+bytes.fromhex(recs[s][0]))
  print(name,h.hexdigest(),sum(recs[s][1] for s in ks),len(ks),flush=True)
 else:
  if line.strip():print(line,end='',file=sys.stderr)
assert roots, 'no roots'
