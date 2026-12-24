import panel,json,collections,hashlib,pathlib
q=panel.q;d=q/'delivery';out={}
def rows(glob):return [json.loads(l) for p in sorted(d.glob(glob)) for l in p.read_text().splitlines()]
def counts(a):return dict(sorted(collections.Counter(a).items()))
for ed in ('e3','e4'):
 b={x['id']:x for x in rows('BEFORE-'+ed+'-*.jsonl') if 'reference' in x}
 a={x['id']:x for x in rows('AFTER-'+ed+'-*.jsonl') if 'template' in x}
 assert len(b)==len(a)==3300
 raw=panel.panel(ed);n={x['id']:x for x in rows('NATIVE-'+ed+'-*.jsonl')}
 p0=rows('PREP-'+ed+'-before-*.jsonl');p1=rows('PREP-'+ed+'-after-*.jsonl')
 assert len(p0)==len(p1)==3300
 r={'mutations':counts(f"{x['reference']}:{x['writer']}->{a[i]['writer']}" for i,x in b.items()),
    'prepare_only_before':counts(x['status'] for x in p0),'prepare_only_after':counts(x['status'] for x in p1),
    'reference0_same_code':sum(x['reference']==0 and x.get('code')==a[i].get('code') for i,x in b.items()),
    'native':counts(f"{x['status']}:{x.get('exit')}:{x.get('bytes')}" for x in n.values()),
    'emitted_ref2_unique_texts':len({x['code'] for x in b.values() if x['reference']==2 and x['writer']=='EMIT'}),
    'remaining_ref2_reasons':counts(x['refmsg'] for i,x in b.items() if x['reference']==2 and a[i]['writer']=='EMIT')}
 for k in ('healthy','fresh'):
  b1={x['id']:x for x in rows('BEFORE-'+ed+'-'+k+'*.jsonl')};a1={x['id']:x for x in rows('AFTER-'+ed+'-'+k+'*.jsonl')}
  r[k]=counts(f"{x['writer']}->{a1[i]['writer']}:same-code={x.get('code')==a1[i].get('code')}" for i,x in b1.items())
  assert len(b1)==len(a1)
 out[ed]=r
 with (d/f'DOCUMENTS-EMITTED-REF2-{ed}.jsonl').open('w') as f:
  for i,x in sorted(b.items(),key=lambda kv:int(kv[0])):
   if x['reference']==2 and x['writer']=='EMIT':
    z=raw[int(i)][-1];assert hashlib.sha256(z).hexdigest()==x['sha256']
    print(json.dumps({'id':i,'sha256':x['sha256'],'document_bytes':z.decode(),'reference':x['refmsg'],'original_native_status':n[i]['status'],'exit':n[i]['exit'],'stdout_bytes':n[i]['bytes'],'fixed_writer':a[i]['writer']},ensure_ascii=True,separators=(',',':')),file=f)
print(json.dumps(out,indent=2))
