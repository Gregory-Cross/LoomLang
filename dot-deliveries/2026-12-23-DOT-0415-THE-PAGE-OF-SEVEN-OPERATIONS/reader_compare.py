import pathlib,json,sys,hashlib,collections
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P/'reader'));import evaluator as e
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(z):return e.canonical(z).encode()
rows=[];diff=[]
for path in sorted((P/'starts').glob('*.json')):
 d=json.loads(path.read_bytes());x=d['pool']['x'];y=d['pool'].get('y',x);op=d['program']['definitions']['d']['sites']['r'][1]
 def value(n,k):
  if type(n)==int:return e.nat(n,e.ZERO.reference if not n else k)
  return e.Value('tuple',k,children=(value(x,'x'),))
 left=value(x,'x');right=value(y,'y' if 'y'in d['pool'] else 'x')
 for o in ('ordinary','linked-exact'):
  expected=[json.loads(l) for l in (P/'records'/f'{d["start"]}-{o}.jsonl').read_bytes().splitlines()];a=expected[-2];proj=expected[-1]
  ctx=e.Context(definition='d',occurrence='r',activation=1,committed_prefix=3,committed_pair=(3,0),latest_debit=(1,0),initial=tuple(a['initial']),observer=o,batch=d['batch'],start=d['start'],start_context=a['start_context'],operands=a['source']['operands'],after=d['context']['schedule'].get('after') if type(d['context']['schedule'])==dict else None,cause='test')
  b,v=e.event(op,left,right,*a['balances_before'],ctx);q=e.top_projection(b,v)
  rows.append(dict(name=d['start'],observer=o,event_match=canon(a)==canon(b),projection_match=canon(proj)==canon(q),expected_event=sha(canon(a)),actual_event=sha(canon(b)),expected_projection=sha(canon(proj)),actual_projection=sha(canon(q))))
  if a!=b or proj!=q:diff.append(dict(name=d['start'],observer=o,event_keys=[k for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)],author_event=a,reader_event=b,author_projection=proj,reader_projection=q))
(P/'READER-COMPARISON.json').write_text(json.dumps(rows,indent=2)+'\n');(P/'READER-DIFFERENCES.json').write_text(json.dumps(diff,ensure_ascii=False,indent=2)+'\n')
print(collections.Counter((r['event_match'],r['projection_match']) for r in rows))
for r in diff:print(r['name'],r['observer'],r['event_keys'])
