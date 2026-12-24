"""Three bounded post-reveal controls when bulk lock not available; no native run."""
import gzip,json,hashlib,pathlib,sys
import corpus,read_root,source_bind
r=corpus.root
names=['a-case-over-the-empty-tuple-of-the-document','a-choice-name-may-be-empty','Gap21-of-the-edition']
exp={x['name']:x for x in map(json.loads,(r/'compiler/m2/editions/E3/tests/expected.jsonl').read_text().splitlines()) if x['name'] in names}
record={}
for line in gzip.open(r/'compiler/m2/editions/E3/tests/records.jsonl.gz','rt'):
 n,o,t=json.loads(line)
 if n in names:record[n,o]=t
rows=[]
for n in names:
 p=r/'compiler/m2/editions/E3/tests/documents'/(n+'.json')
 raw=p.read_bytes()[:-1];d=json.loads(raw);b=corpus.a1_emit.emit(raw,'production')[0]
 b=b.encode() if isinstance(b,str) else b
 v=read_root.parse(b.decode());assert read_root.g.print_back(v)==b.decode()
 try:source=source_bind.check(d,v)
 except Exception as e:source='UNVERIFIED '+str(e)
 ocomp=[]
 for o in ('ordinary','linked-exact'):
  a=exp[n]['answers'][o];t=record.get((n,o),'')
  if a['ending']!='return':continue
  assert corpus.h(t.encode())==a['sha256']
  xs=[json.loads(x) for x in t.splitlines()]
  actual=[(x['site'],x['event']) for x in xs if x.get('kind')=='private-event']
  ocomp.append(dict(observer=o,reference_sha=a['sha256'],event_order_match=actual==v['observed'],events=len(actual)))
 rows.append(dict(name=n,source_sha=corpus.h(raw),text_sha=corpus.h(b),structural=True,roundtrip=True,step_count=len(v['steps']),peak_owner=v['maxlive'],subject_match=source,record_site_event=ocomp))
print(json.dumps(rows,indent=2))
