"""Recheck frozen selected scale models, preserve original physical caps. No larger native runs."""
from common import *
card=sys.argv[1];D=P/card;sys.path.insert(0,str(D));import checker as ck
if card=='0359':import fixtures
else:import extension as ext
A=list(map(json.loads,archive(D,'SCALE-NATIVE.jsonl').splitlines()));rows=[]
for r in A:
 d=ck.document(fixtures.unpack(r['input'])if card=='0359'else ck.unpack(r['input']),r['key'],{'W':10**7,'C':10**7});a,_=modeled(d,timeout_s=4,Wcap=10**7,Ecap=10**6);a.update(key=r['key'],old=[r['W'],r['C'],r['E']],agreement=a['status']=='RETURN' and all(a[k]==r[k]for k in ('W','C','E')));rows.append(a);print(card,r['key'],a['status'],a['agreement'],flush=True)
(D/'R1-SCALE-REPLAY.json').write_bytes(enc(rows))
if card=='0359':
 import scale
 old=list(map(json.loads,(D/'ISOLATE-ALL.jsonl').open()));z=[]
 for r in old:
  t=time.monotonic();a=scale.fast_isolate(r['n']);ok=all(a[k]==r[k]for k in ('W','C','E','within10M','root_sha256'));assert ok;z.append(dict(n=r['n'],W=a['W'],C=a['C'],E=a['E'],within10M=a['within10M'],seconds=time.monotonic()-t))
 (D/'R1-ISOLATE-RECURRENCE.json').write_bytes(enc(z));print('isolates recurrence',len(z),'max fitting',max(x['n']for x in z if x['within10M']),flush=True)
