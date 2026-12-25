import pathlib,hashlib,json,shutil
Q=pathlib.Path('q0686'); W=pathlib.Path((Q/'workpath').read_text().strip()); I=Q/'inputs'
m=json.loads((Q/'public-inputs.json').read_text())
def walk(x):
 if isinstance(x,list):
  for a in x:yield from walk(a)
 elif isinstance(x,dict):
  if 'path' in x and 'sha256' in x:yield x
  else:
   for a in x.values():yield from walk(a)
by={x['path']:x['sha256'] for x in walk(m)}
def verify(rel):
 p=I/rel; h=hashlib.sha256(p.read_bytes()).hexdigest(); assert h==by[rel],(rel,h,by[rel]);return p,h
used=[]
for rel in by:
 if rel.startswith('reference/lean/') and rel.endswith('.lean') and (I/rel).is_file():
  p,h=verify(rel); dst=W/rel.removeprefix('reference/lean/');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);used.append(dict(path=rel,sha256=h))
root='cloud-deliveries/2026-12-24-proofs-joined/'
extract=[]
for fn in ['e3/03-program-10.patch','e4/01-program-08.patch','e4/02-program-10.patch','e4/03-program-13.patch']:
 p,h=verify(root+fn);used.append(dict(path=root+fn,sha256=h))
 body=[];name=None;new=False
 def finish():
  if body and name and new and name.startswith('reference/lean/') and name.endswith('.lean'):
   b=''.join(row[1:] for row in body if row.startswith('+') and not row.startswith('+++')).encode()
   dst=W/name.removeprefix('reference/lean/');dst.parent.mkdir(parents=True,exist_ok=True)
   if dst.exists(): assert dst.read_bytes()==b, name
   else:dst.write_bytes(b)
   extract.append(dict(path=name,sha256=hashlib.sha256(b).hexdigest(),patch=root+fn))
 for l in p.read_text().splitlines(True):
  if l.startswith('diff --git '):finish();name=None;new=False;body=[]
  elif l.startswith('new file mode '):new=True
  elif l.startswith('+++ b/'):name=l[6:].rstrip()
  elif new and name and l.startswith('+'):body.append(l)
 finish()
# exact prior checked modules from sealed manifests
prior={'0680':['Order680.lean','RootCount680.lean','Primitive680.lean','ActualSize680.lean'],
 '0674':['Complete09Math674.lean','Code/CompleteMath674.lean','Code/Cover674.lean','Code/CompleteSource674.lean','Code/Complete674.lean'],
 '0679':['PrimeComplete679.lean'], '0683':['lean/Evidence683.lean','lean/AcceptedE3683.lean','lean/AcceptedE4683.lean']}
# 0679 dependency included transitively in 0680 manifest but not in 0686 inputs? verify exact closure from 0680 authorized input.
for n,paths in prior.items():
 found=list((I/'dot-deliveries').glob('*DOT-'+n+'-*'))
 if not found:continue
 d=found[0]; mf=d/'OUTPUT_BINDINGS.json'; rel=str(mf.relative_to(I)); h=hashlib.sha256(mf.read_bytes()).hexdigest()
 if rel in by:assert h==by[rel],rel
 else: print('no direct manifest binding',rel);continue
 used.append(dict(path=rel,sha256=h)); out={x['path']:x['sha256'] for x in walk(json.loads(mf.read_text()))}
 for f in paths:
  src=d/f
  if not src.is_file():continue
  h=hashlib.sha256(src.read_bytes()).hexdigest();assert h==out[f],f
  dst=W/'lean'/pathlib.Path(f).name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);used.append(dict(path=str(src.relative_to(I)),sha256=h))
(W/'lean').mkdir(exist_ok=True)
(Q/'delivery'/'INPUT_BINDINGS.json').write_text(json.dumps(used,indent=2)+'\n')
(Q/'delivery'/'PATCH-EXTRACT.json').write_text(json.dumps(extract,indent=2)+'\n')
print('verified',len(used),'extracted',len(extract))
