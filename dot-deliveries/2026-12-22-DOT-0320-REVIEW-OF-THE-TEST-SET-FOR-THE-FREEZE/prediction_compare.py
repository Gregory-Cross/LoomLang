"""Inspect already captured author prediction metadata and archived exact expectations."""
import pathlib,json,collections,gzip,hashlib
S=pathlib.Path('../suite')
first={};last={};versions={}
for i in range(1,9):
 for x in map(json.loads,open(S/f'predictions/FROZEN-{i}.jsonl')):
  first.setdefault(x['name'],(i,x));last[x['name']]=(i,x)
  versions.setdefault(x['name'],[]).append(i)
r=[x for x in map(json.loads,open(S/'set/EXPECTED.jsonl')) if x['source']=='new']
def difference(entry,p):
 obs=p['observer'] or 'linked-exact';a=p['today'] or p['predicted'];have=entry['today'][obs]
 if isinstance(a,str):a={'ending':a}
 return {k:[v,have.get(k)] for k,v in a.items() if have.get(k)!=v}
result=[]
for e in r:
 n=e['name'];a,x=first[n];b,y=last[n]
 result.append({'name':n,'first_version':a,'latest_version':b,'first_differences':difference(e,x),'latest_differences':difference(e,y),'predicted_keys':sorted(y['predicted']),'version_binds_document_hash':'document_sha256' in y})
with open('PREDICTION-COMPARE.jsonl','w') as f:
 for x in result:f.write(json.dumps(x,ensure_ascii=False)+'\n')
print('new selected',len(r),'first-vs-final differences',sum(bool(x['first_differences']) for x in result),'latest differences',sum(bool(x['latest_differences']) for x in result))
print('prediction keys',dict(collections.Counter(k for x in result for k in x['predicted_keys'])))
print('no doc hash',sum(not x['version_binds_document_hash'] for x in result))
for x in result:
 if x['first_differences']:print(x['name'],x['first_differences'])
# Full archive and document-integrity comparison, not semantic independent derivation.
allrows=[json.loads(l) for l in open(S/'set/EXPECTED.jsonl')]
for row in allrows:
 assert hashlib.sha256((S/'set'/(row['name']+'.json')).read_bytes()).hexdigest()==row['document_sha256']
for mode in ('today','frozen'):
 arc={}
 for l in gzip.open(S/'set'/f'records-{mode}.jsonl.gz','rt'):
  n,o,t=json.loads(l);assert (n,o) not in arc;arc[n,o]=t.encode('utf8')
 expected={(r['name'],o):r[mode][o] for r in allrows for o in ('ordinary','linked-exact') if r[mode][o]['exit']==0}
 assert set(arc)==set(expected)
 for k,b in arc.items():
  assert b.endswith(b'\n') and hashlib.sha256(b).hexdigest()==expected[k]['sha256']
 print(mode,'exact archive coverage and digest',len(arc),'of 264 (others exit2)')
