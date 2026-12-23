import glob,lzma,base64,json,collections,hashlib,pathlib
ROOT=pathlib.Path(__file__).resolve().parent
def unpack(globpat):
 p=sorted(glob.glob(str(ROOT.parent/'inputs/dot-deliveries'/globpat)))
 return lzma.decompress(base64.b64decode(b''.join(open(x,'rb').read() for x in p)))
actual=[json.loads(x) for x in (ROOT/'mixed.jsonl').read_bytes().splitlines()]
prior=[json.loads(x) for x in unpack('*0433*/ACTUAL-R1.*').splitlines()]
source=json.loads(unpack('*0429*/PACKED*'))
expected={(x['start'],x['policy']):x for x in source['records'] if x['observer']=='ordinary'}
assert len(actual)==len(expected)==len(prior)==4000
m=collections.Counter(); examples={}; direct=collections.Counter()
ops={'mul','divmod','shl','shr','and','or','xor'}
for a,b in zip(actual,prior):
 key=(a['id'],a['policy']); assert key==(b['id'],b['policy'])
 e=expected[key]
 for k in ['status','settled','nextName']:
  # malformed rows have no numeric summary in compact baseline
  if k in b and a[k]!=b[k]:
   m[k]+=1;examples.setdefault(k,(key,a[k],b[k]))
 pe=[{k:x[k] for k in ['site','visit','debit']} for x in b['events'] if 'Commit' in x['phases']]
 if a['events']!=pe:
  m['commits']+=1; examples.setdefault('commits',(key,a['events'],pe))
 be=[{k:x[k] for k in ['site','visit','row','phases','requested','deficits','stop','before','settled','debit','nextName']} for x in b['events'] if x['event'] in ops]
 if a['extra']!=be:
  m['extra']+=1; examples.setdefault('extra',(key,a['extra'],be))
 er=[r for r in e['records'] if r.get('kind')=='private-event']
 ep=[dict(site=r['site'],visit=r['visit'],debit=r['event_debit']) for r in er if any(f.get('phase')=='Commit' for f in r['fragments'])]
 if a['events']!=ep:
  direct['commits']+=1; examples.setdefault('direct_commits',(key,a['events'],ep))
 if er and a['settled']!=er[-1]['settled']:
  direct['settled']+=1; examples.setdefault('direct_settled',(key,a['settled'],er[-1]['settled']))
print('4000 starts/policies; compact 0433 difference counts',dict(m))
print('direct 0429 ordinary-record difference counts',dict(direct))
print('examples',json.dumps(examples,sort_keys=True))
print('actual sha256',hashlib.sha256((ROOT/'mixed.jsonl').read_bytes()).hexdigest())
