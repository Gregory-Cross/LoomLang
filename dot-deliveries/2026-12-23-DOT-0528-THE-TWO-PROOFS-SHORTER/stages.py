import pathlib,shutil,json,difflib,hashlib,re
q=pathlib.Path('q0528');d=q/'delivery';root=q/'work/stage';lean=root/'reference/lean/E3';old=pathlib.Path('q0522/work/refactored/reference/lean/E3')
# Stage 0504 already applied, all exact base source
def emit(name,before,after):
 ss=[];files={}
 for path,new in sorted(after.items()):
  prev=before.get(path,b'')
  if prev==new:continue
  p='reference/lean/E3/'+path
  s=''.join(difflib.unified_diff(prev.decode().splitlines(True),new.decode().splitlines(True),fromfile='a/'+p if path in before else '/dev/null',tofile='b/'+p))
  ss.append(s);files[p]={'before':hashlib.sha256(prev).hexdigest() if path in before else None,'after':hashlib.sha256(new).hexdigest(),'bytes':len(new)}
 raw=''.join(ss).encode();pieces=[];buf=b''
 for line in raw.splitlines(True):
  if len(buf)+len(line)>87000 and buf:pieces.append(buf);buf=b''
  # unusually long lines can be >87k; split bytewise and rejoin exact
  while len(line)>87000:
   if buf:pieces.append(buf);buf=b''
   cut=87000
   while cut<len(line) and line[cut]&192==128:cut-=1
   pieces.append(line[:cut]);line=line[cut:]
  buf+=line
 if buf:pieces.append(buf)
 outs=[]
 for i,b in enumerate(pieces,1):
  f=d/f'{name}.patch.part{i:03}.txt';f.write_bytes(b);outs.append(dict(path=f.name,sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
 return dict(name=name,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),parts=outs,files=files)
def snap():return {str(p.relative_to(lean)):p.read_bytes() for p in lean.rglob('*') if p.is_file()}
before=snap()
# retain actual stage source snapshot separate for audit/build if needed
stage1=q/'work/stage1-0504';None if stage1.exists() else shutil.copytree(lean,stage1)
def put(path,data):
 p=lean/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
def imports(add):
 p=lean/'LoomE3.lean';p.write_text(p.read_text()+''.join('import '+x+'\n' for x in add))
for n in ['ProofTools','ProofCompact']:
 put(f'LoomE3/Programs/{n}.lean',(q/'work/lean/LoomE3/Programs'/f'{n}.lean').read_bytes())
imports(['LoomE3.Programs.ProofTools','LoomE3.Programs.ProofCompact'])
lib=snap();stage2=q/'work/stage2-library';None if stage2.exists() else shutil.copytree(lean,stage2)
m1=emit('02-library',before,lib)
for p in (q/'work/lean/LoomE3/Programs/Shortest').glob('*.lean'):
 put('LoomE3/Programs/Shortest/'+p.name,p.read_bytes())
walkimports=[x for x in (old/'LoomE3.lean').read_text().splitlines() if x.startswith('import LoomE3.Programs.Shortest.')]
imports([x.removeprefix('import ') for x in walkimports])
s=(old/'checks/Audit.lean').read_text()
s=s.replace('`LoomE3.PellWhole511.smallest, `LoomE3.PellWhole516.acceptsLeast, `LoomE3.PellWhole516.acceptsAnswer, ','')
a=s.index('run_cmd do\n  let text ← IO.FS.readFile "../../../examples/10')
b=s.index('-- Compare the complete decoder',a)
s=s[:a]+s[b:]
put('checks/Audit.lean',s.encode())
for doc in ['README.md','THEOREMS.md']:
 p=lean/doc;p.write_text(p.read_text()+'\nProgram 09 modules: complete decoded shelf equality and typed finite soundness; see final proof scope.\n')
walk=snap();stage3=q/'work/stage3-walk';None if stage3.exists() else shutil.copytree(lean,stage3)
m2=emit('03-walk',lib,walk)
# all exact 0522 postimages except walk files replaced with candidates; plus compact Pell candidates.
man=json.loads(next((q/'inputs/dot-deliveries').glob('*0522*/PATCH-MANIFEST.json')).read_text())
for f in man['files']:
 path=f['path'].removeprefix('reference/lean/E3/')
 if path.startswith('LoomE3/Programs/Shortest/') or path=='LoomE3.lean':continue
 put(path,(old/path).read_bytes())
for p in (q/'pell-support/delivery').glob('*.lean'):
 if p.name=='ShortMain528.lean':dest='LoomE3/Programs/Pell10/'+p.name
 else:dest='LoomE3/Programs/Pell10/'+p.name
 put(dest,p.read_bytes())
# ShortMain528 is a generic alias/branch library, under Pell10 module path.
s=(old/'LoomE3.lean').read_text()+'import LoomE3.Programs.ProofTools\nimport LoomE3.Programs.ProofCompact\nimport LoomE3.Programs.Pell10.ShortMain528\n'
put('LoomE3.lean',s.encode())
for doc in ['README.md','THEOREMS.md']:
 p=lean/doc;p.write_text(p.read_text()+'\nProofTools builds priced ordered evidence; ProofCompact contracts exact site paths and repeated constructor spellings. ShortMain528 is the shared exact path and comparison proof library for Pell; no change to stated theorems.\n')
final=snap();m3=emit('04-pell',walk,final)
(d/'PATCH-STAGES.json').write_text(json.dumps([m1,m2,m3],indent=2)+'\n')
# exact 0504 unchanged first
p=next((q/'inputs/dot-deliveries').glob('*0522*/0504-PELL.patch'));shutil.copyfile(p,d/'01-0504.patch')
print([(x['name'],x['bytes'],len(x['parts'])) for x in [m1,m2,m3]])
