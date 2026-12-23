"""Independent packaging and prefix arithmetic audit. No program execution."""
from pathlib import Path
import json,hashlib,collections
p=Path('.').resolve();u=p.parent/'inputs'
def h(b):return hashlib.sha256(b).hexdigest()
def c(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
ix=json.loads((p/'INDEX.json').read_text())
def indexed(k):
 cache={};out=[]
 for j,r in enumerate(ix[k],1):
  if r['file'] not in cache:cache[r['file']]=(p/r['file']).read_bytes().splitlines(keepends=True)
  assert r['index']==j
  b=cache[r['file']][r['line']-1];assert len(b)==r['bytes'] and h(b)==r['sha256']
  out.append(json.loads(b))
 assert len(out)==sum(len(x) for x in cache.values())
 return out
docs=indexed('documents');answers=indexed('answers');rows=indexed('tapes')
original={d['start']:d for d in map(json.loads,next(u.rglob('STARTS.jsonl')).read_text().splitlines())}
tapes=collections.defaultdict(list)
for row in rows:
 tapes[row['donor']].append(row['event']);assert row['row']==len(tapes[row['donor']])
assert len(docs)==len(answers)==220 and len({x['start'] for x in docs})==220
assert len({(a['donor'],tuple(d['context']['schedule']['selection']),d['context']['schedule']['after']) for d,a in zip(docs,answers) if a['kind']=='scheduled'})==200
cnt=collections.Counter()
for d,a in zip(docs,answers):
 assert d['start']==a['name']
 src=original[a['donor']]
 # Exact source order of every preserved subtree, not merely equality of map.
 for k in ['pool','admissions','offered','declarations','program','builtin_pool']:
  assert list(d.keys())==list(src.keys()) and json.dumps(d[k],separators=(',',':'))==json.dumps(src[k],separators=(',',':'))
 for k,v in src['context'].items():
  if k!='schedule':assert d['context'][k]==v
 s=d['context']['schedule'];g=[d['grant']['W'],d['grant']['C']]
 if a['ending']=='tool-error':
  assert a['balances'] is None and a['ordinary_projection'] is None and a['linked_projection'] is None and a['exit']==2 and a['trace_rows']==0
  assert a['trace_sha256']==h(b'[]\n')
 else:
  tape=tapes[a['donor']];hits=[i for i,x in enumerate(tape) if x['site']==s['selection']]
  if not hits:
   assert a['ending']=='return';events=tape
  else:
   assert len(hits)==1 and a['ending']=='interrupt';i=hits[0];target=tape[i]
   z=s['after'];prior=tape[:i];p0=target['price'];q=[sum(t['event_debit'][k] for t in prior) for k in (0,1)]
   debit=p0 if z=='commit' else [0,0];q=[q[k]+debit[k] for k in (0,1)]
   last={**target,'phase':z,'requested':None if z=='before-quote' else p0,'event_debit':debit,'outstanding_at_stop':p0 if z=='hold' else [0,0],'available_after_settlement':[g[k]-q[k] for k in (0,1)]}
   events=prior+[last]
   assert a['last_event']==last and a['stop']['subject_cuts']==target['subjects'][::-1]
   assert a['stop']['release_once']==(p0 if z=='hold' else None)
   assert a['stop']['outstanding_final']==[0,0]
   assert a['stop']['committed_prefix']==i+(z=='commit')
   assert a['ordinary_projection']=={'stop':{'cause':s['cause']},'public_actions':[],'later_readable_state':{}}
  paid=[t for t in events if t['phase']=='commit'];pair=[sum(t['event_debit'][k] for t in paid) for k in (0,1)]
  balance=[g[k]-pair[k] for k in (0,1)]
  assert a['committed_pair']==pair and a['committed_prefix']==len(paid) and a['balances']==balance
  xs=[t for t in paid if t['site']==d['selection']]
  expect={'selected_debit':xs[0]['event_debit'] if xs else [0,0],'available':xs[0]['available_after_settlement'] if xs else balance}
  assert {k:a['linked_projection'][k] for k in expect}==expect
  assert a['trace_rows']==len(events) and a['trace_sha256']==h((c(events)+'\n').encode())
  cnt['rows']+=len(events)
 cnt[a['ending']]+=1
assert cnt=={'interrupt':200,'tool-error':15,'return':5,'rows':6529}
print('PASS independent document-index order, exact source subtrees, uniqueness, 220 terminal projections and reconstructed prefix digests;',dict(cnt))
