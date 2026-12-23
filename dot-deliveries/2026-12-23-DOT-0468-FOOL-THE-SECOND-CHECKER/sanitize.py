import pathlib,json,hashlib,os
d=pathlib.Path(__file__).resolve().parent;w=d.parent/'work';w.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
out=[]
for name in ['CONTINUATION.jsonl','NEW-E3-RESULTS.jsonl','NEW-E3-R2-RESULTS.jsonl','RUNTIME.jsonl']:
 p=d/name
 if not p.exists():continue
 raw=p.read_bytes(); rows=[]
 for l in raw.splitlines():
  if not l.startswith(b'{'):continue
  r=json.loads(l)
  for key in ('first_diff','firstdiff'):
   if key in r:
    v=r[key]
    if isinstance(v,dict):r[key]={**{k:x for k,x in v.items() if k in ('line','length_diff')},**{k+'_snippet_sha256':sha(str(x).encode()) for k,x in v.items() if k in ('ref','actual')}}
  for v in r.values():
   if isinstance(v,dict) and 'stderr_head' in v:
    a=v.pop('stderr_head');v.update(stderr_head_sha256=sha(a.encode()),stderr_head_bytes=len(a.encode()))
  if 'error' in r:
   # errors here are source-generation/rig labels, retain known bounded categories only
   e=r.pop('error');r['error_sha256']=sha(e.encode());r['error_category']=e if e in ('runtime bundle changes','descriptor labels other than K0 and H0') else 'other (raw retained privately)'
  rows.append(r)
 dest=w/('RAW-'+name);dest.write_bytes(raw)
 p.write_text(''.join(json.dumps(r)+'\n' for r in rows));out.append(dict(name=name,raw_sha256=sha(raw),raw_bytes=len(raw),public_sha256=sha(p.read_bytes()),rows=len(rows)))
(d/'RAW-LEDGER-BINDINGS.json').write_text(json.dumps(out,indent=2)+'\n')
