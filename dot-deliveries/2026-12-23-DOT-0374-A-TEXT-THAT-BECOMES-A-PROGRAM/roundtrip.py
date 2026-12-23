"""Bound corpus scan and canonical graph round trip; archive checks are exact."""
import base64,collections,gzip,io,json,pathlib,sys,tarfile
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent));import notation as N
p=pathlib.Path(sys.argv[1]);root=p/'inputs';out=p/'work';out.mkdir(exist_ok=True)
items=[];scan=[]
def extract(name,b):
 try:a=N.load(b)
 except (ValueError,TypeError,UnicodeDecodeError):return
 if type(a)is not dict:return
 g=a.get('program',a)
 if type(g)is dict and set(g)=={'entry','definitions'}:items.append((name,g,N.sha(b),len(b)))
for f in sorted(root.rglob('*.json')):extract(f.relative_to(root).as_posix(),f.read_bytes())
for f in sorted(root.rglob('*.jsonl')):
 for i,line in enumerate(f.read_bytes().splitlines(),1):extract(f.relative_to(root).as_posix()+':'+str(i),line)
for m in sorted(root.rglob('*ARCHIVE*.json')):
 a=N.load(m.read_bytes())
 if type(a)is list:
  for q in a:
   z=base64.b64decode(''.join((m.parent/x).read_text().strip() for x in q['parts']));assert N.sha(z)==q['compressed_sha256']
   b=gzip.decompress(z);assert N.sha(b)==q['raw_sha256'] and len(b)==q['raw_bytes']
   before=len(items)
   for j,line in enumerate(b.splitlines(),1):extract(m.relative_to(root).as_posix()+'/'+q['name']+':'+str(j),line)
   scan.append(dict(manifest=m.relative_to(root).as_posix(),name=q['name'],verified_bytes=len(b),graphs=len(items)-before))
 elif a['codec']=='tar+gzip+base64':
  z=base64.b64decode(''.join((m.parent/q['path']).read_text().strip() for q in a['parts']));assert N.sha(z)==a['compressed_sha256'];b=gzip.decompress(z);assert N.sha(b)==a['tar_sha256']
  with tarfile.open(fileobj=io.BytesIO(b)) as t:
   for q in a['members']:
    raw=t.extractfile(q['path']).read();assert N.sha(raw)==q['sha256'] and len(raw)==q['bytes'];before=len(items)
    if q['path'].endswith('.json'):extract(m.relative_to(root).as_posix()+'/'+q['path'],raw)
    elif q['path'].endswith('.jsonl'):
     for j,line in enumerate(raw.splitlines(),1):extract(m.relative_to(root).as_posix()+'/'+q['path']+':'+str(j),line)
    scan.append(dict(manifest=m.relative_to(root).as_posix(),name=q['path'],verified_bytes=len(raw),graphs=len(items)-before))
 elif a['codec']=='gzip+base64':
  z=base64.b64decode(''.join((m.parent/q['path']).read_text().strip() for q in a['chunks']));assert N.sha(z)==a['compressed_sha256'];b=gzip.decompress(z);assert N.sha(b)==a['sha256'] and len(b)==a['bytes'];scan.append(dict(manifest=m.relative_to(root).as_posix(),name=a['path'],verified_bytes=len(b),graphs=0))
 else:raise ValueError('archive form')
seen={}
for path,g,h,size in items:
 gh=N.sha(N.canonical(g));cc=collections.Counter(x[0] for d in g['definitions'].values() for x in d['sites'].values())
 if gh not in seen:
  txt=N.inverse(g);p1,m,d=N.parse(txt,graph_only=True);p2,m2,d2=N.parse(txt,graph_only=True)
  assert N.canonical(p1)==N.canonical(g)==N.canonical(p2),(path,gh)
  assert m==m2 and len(m['definitions'])==len(g['definitions']) and sum(map(len,m['sites'].values()))==sum(cc.values())
  # Exact map coverage, line bounds and matching token at each site.
  ls=txt.splitlines()
  for name,ss in m['sites'].items():
   for s,loc in ss.items():assert ls[loc['line']-1][loc['column']-1:].startswith(loc['word']),(name,s,loc)
  try:v,_,_=N.parse(txt,external_pool=True);strict='MATCH' if N.canonical(v)==N.canonical(g) else 'DIFF'
  except N.Error as e:strict=str(e)
  seen[gh]=dict(graph_sha256=gh,definitions=len(g['definitions']),sites=sum(cc.values()),ops=dict(cc),source_lines=len(ls),graph_match=True,map_complete=True,strict=strict)
  (out/(gh+'.loom')).write_text(txt)
  (out/(gh+'.map.json')).write_bytes(N.canonical(m))
 print(json.dumps(dict(path=path,raw_sha256=h,raw_bytes=size,**seen[gh]),ensure_ascii=False),flush=True)
(p/'delivery/ARCHIVE-SCAN.json').write_text(json.dumps(scan,indent=2)+'\n')
(p/'delivery/UNIQUE-GRAPHS.json').write_text(json.dumps(list(seen.values()),indent=2)+'\n')
