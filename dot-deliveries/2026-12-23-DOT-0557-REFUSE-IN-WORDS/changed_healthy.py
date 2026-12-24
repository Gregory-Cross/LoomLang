import panel,json,sys,subprocess,hashlib,tempfile
q=panel.q
for ed in ('e3','e4'):
 before={r['id']:r for r in map(json.loads,(q/'delivery'/f'BEFORE-{ed}-healthy.jsonl').read_text().splitlines())}
 after={r['id']:r for r in map(json.loads,(q/'delivery'/f'AFTER-{ed}-healthy.jsonl').read_text().splitlines())}
 docs=dict(panel.docs(ed) if ed=='e3' else [(str(i),r+b'\n') for i,r in enumerate((q/ed/'compiler/m2/editions/E4/tests/starts.jsonl').read_bytes().split(b'\n')[:-1])])
 for name,a in after.items():
  b=before[name]
  if a['writer']==b['writer'] and a.get('code')==b.get('code'):continue
  raw=docs[name];assert hashlib.sha256(raw).hexdigest()==a['sha256']
  try:
   d=json.loads(raw);key=d['batch']+'/'+d['start']
  except (TypeError,KeyError,ValueError):key='start/unread'
  with tempfile.TemporaryFile() as f:
   p=subprocess.run([str(q/('ref-'+ed)/'evaluator'),key,'ordinary','program-stdin',str(len(raw))],input=raw,stdout=f,stderr=subprocess.PIPE,timeout=2)
   print(json.dumps({'edition':ed,'id':name,'sha256':a['sha256'],'before':b['writer'],'after':a['writer'],'refexit':p.returncode,'refbytes':f.tell(),'diagnostic':p.stderr.decode(errors='replace')[:180]}))
