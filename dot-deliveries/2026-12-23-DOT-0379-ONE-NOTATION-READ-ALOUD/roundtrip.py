import base64,collections,gzip,io,json,pathlib,sys,tarfile,importlib.util
from notation import *
P=pathlib.Path(__file__).parent;Q=P.parent;R=Q/'inputs'
A=next((R/'dot-deliveries').glob('*0374*'));spec=importlib.util.spec_from_file_location('original',A/'notation.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
items=[];source_skips=[];archive_checks=[]
def add(path,g,b):
 if type(g)is dict and set(g)=={'entry','definitions'} and type(g['definitions']) is dict:
  items.append((str(path),g,sha(b),len(b)))
def extract(name,b):
 try:a=json.loads(b)
 except (ValueError,UnicodeDecodeError):return
 if type(a)is dict:add(name,a.get('program',a),b)
def source(name,b):
 # prior .loom examples have library import in only one case; it binds exact unprovided file.
 try:g,mp,d=old.parse(b.decode(),graph_only=True)
 except Exception as e:
  source_skips.append({'path':str(name),'sha256':sha(b),'reason':str(e)})
  return
 p=pathlib.Path(str(name).split('/')[-1]).stem
 if re.fullmatch('[0-9a-f]{64}',p):assert p==sha(canon(g)),(name,p,sha(canon(g)))
 add(name,g,b)
for f in sorted(R.rglob('*.json')):extract(f.relative_to(R),f.read_bytes())
for f in sorted(R.rglob('*.jsonl')):
 for i,l in enumerate(f.read_bytes().splitlines(),1):extract(str(f.relative_to(R))+':'+str(i),l)
for f in sorted(R.rglob('*.loom')):source(f.relative_to(R),f.read_bytes())
for m in sorted(R.rglob('*ARCHIVE.json')):
 a=json.load(open(m))
 if type(a)is not dict or a.get('codec')!='tar+gzip+base64':raise ValueError('unhandled archive '+str(m))
 for q in a['parts']:
  x=(m.parent/q['path']).read_bytes();assert sha(x)==q['sha256'] and len(x)==q['bytes']
 z=base64.b64decode(''.join((m.parent/q['path']).read_text().strip() for q in a['parts']));assert sha(z)==a['compressed_sha256'] and len(z)==a['compressed_bytes']
 b=gzip.decompress(z);assert sha(b)==a['tar_sha256'] and len(b)==a['tar_bytes']
 with tarfile.open(fileobj=io.BytesIO(b)) as t:
  actual={q.name for q in t.getmembers() if q.isfile()};assert actual=={q['path'] for q in a['members']}
  for q in a['members']:
   raw=t.extractfile(q['path']).read();assert sha(raw)==q['sha256'] and len(raw)==q['bytes'];before=len(items);nm=str(m.relative_to(R))+'/'+q['path']
   if q['path'].endswith('.json'):extract(nm,raw)
   elif q['path'].endswith('.jsonl'):
    for j,l in enumerate(raw.splitlines(),1):extract(nm+':'+str(j),l)
   elif q['path'].endswith('.loom'):source(nm,raw)
   archive_checks.append({'path':nm,'bytes':len(raw),'sha256':sha(raw),'graphs':len(items)-before})
seen={};fail=[]
with open(P/'ROUNDTRIP.jsonl','w') as log:
 for path,g,h,size in items:
  k=sha(canon(g))
  if k not in seen:
   row={'sha256':k,'sites':sum(len(x['sites']) for x in g['definitions'].values()),'defs':len(g['definitions'])}
   try:
    for nn,emit,parse in [('nested',emit_nested,parse_nested),('compact',emit_compact,parse_compact)]:
     text=emit(g);first=parse(text);second=parse(emit(first));assert canon(first)==canon(g)==canon(second),(path,nn)
     row[nn]={'bytes':len(text.encode()),'lines':len(text.splitlines()),'roundtrip':True,'textsha':sha(text.encode())}
    row['explicit_bytes']=len(old.inverse(g).encode())
   except Exception as e:row['error']=repr(e);fail.append((path,k,repr(e)))
   seen[k]=row
  log.write(json.dumps({'path':path,'raw_hash':h,'raw_bytes':size,**seen[k]},ensure_ascii=False,separators=(',',':'))+'\n')
(P/'UNIQUE.json').write_text(json.dumps(list(seen.values()),indent=2)+'\n')
(P/'ARCHIVE-SCAN.json').write_text(json.dumps(archive_checks,indent=2)+'\n')
(P/'SKIPS.json').write_text(json.dumps(source_skips,indent=2)+'\n')
print('instances',len(items),'unique',len(seen),'distinct definitions/sites',sum(x['defs'] for x in seen.values()),sum(x['sites'] for x in seen.values()),'archive members',len(archive_checks),'failed',len(fail),'source skips',len(source_skips))
print('fail',fail[:8]);print('skips',source_skips)
