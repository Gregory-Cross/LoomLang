import pathlib,re,json,hashlib
D=pathlib.Path(__file__).resolve().parent; Q=D.parent; I=Q/'inputs'
for f in json.loads((Q/'public-inputs.json').read_text())['files']:
 b=(I/f['path']).read_bytes();assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256']
p=I/'compiler/m2/runtime/a1_records.c'; s=p.read_text()
# Source-local numeric evidence perturbations, one site each. No change to allocator, bounds, pointer, ownership or control.
func=''; faults=[]
for no,line in enumerate(s.splitlines(),1):
 m=re.match(r'(?:static )?(?:void|bool|size_t|unsigned|const char \*|const cell \*)\s+(\w+)\(',line)
 if m:func=m.group(1)
 if no<105:continue
 for a in re.finditer(r'\bN\(([^()]+)\)',line):
  exp=a.group(1)
  if True:
   faults.append(dict(id=f'R{len(faults)+1:03}',file='a1_records.c',unit='m1_records.c',line=no,helper=func,start=a.start(),end=a.end(),old=a.group(0),new=f'N(({exp})+1)',expected='observed only if this printer branch is reached'))
# Supplement records with private evidence strings changed without affecting branch execution.
for no,line in enumerate(s.splitlines(),1):
 if no<105:continue
 for a in re.finditer(r'\\"phase\\":\\"(Stage|Quote|Commit|HostStop|PairCheck|WorkCheck|SizePass|PositionCheck|Release)\\"',line):
  faults.append(dict(id=f'R{len(faults)+1:03}',file='a1_records.c',unit='m1_records.c',line=no,helper='phase printer',start=a.start(),end=a.end(),old=a.group(0),new=a.group(0).replace(a.group(1),a.group(1)+'Wrong'),expected='observed only if this phase is reached'))
# Numeric price/scan faults are not pointer/storage mutations; one observable reported-price duplicate only avoided.
for f in faults:
 l=s.splitlines()[f['line']-1];assert l[f['start']:f['end']]==f['old']
assert len(faults)>=80,len(faults)
(D/'FAULTS.json').write_text(json.dumps(faults,indent=1)+'\n')
# fixed old panel: a stratified subset of bound E3 JSON files, not all stored starts; offer both observers.
root=I/'compiler/m2/editions/E3'; candidates=[]
for p in sorted(root.rglob('*.json')):
 try:
  d=json.loads(p.read_text())
  if not (isinstance(d,dict) and d.get('context',{}).get('descriptors',{}).get('profile') in ('a3a-pair','a3b-pair') and 'program' in d):continue
 except:continue
 candidates.append(p.relative_to(I).as_posix())
wanted=['mixed/MixA','mixed/MixB','mixed/Direct','mixed/ThroughLet','mixed/Fail','mixed/Entry','mixed/ZeroNew','mixed/NoRules','mixed/BareArg','mixed/CallShort','derived/N1-compare','derived/N1-sub','derived/N8-tuple-short','derived/N8-payload-exact','prices/add13-F','prices/add13-W','prices/add22-C','prices/compare12-F','prices/compare21-W','prices/Fields-F','prices/Slots-C','prices/Outside-F','prices/Inside-F','prices/EmptyLen-F','prices/CaseHit-F','prices/CaseIndex-F','prices/CaseLen-F','prices/Repeat-F','prices/Nest-F','prices/NoneHit-F']
panel=[x for a in wanted for x in candidates if x.endswith('/'+a+'.json')]
(D/'STORED.json').write_text(json.dumps({'enumerated':candidates,'frozen_panel':panel},indent=1)+'\n')
(D/'FREEZE.md').write_text(f'# Pre-run freeze\n{len(faults)} single-site print/evidence faults, all nonmemory; exact source coordinates and expected applicability frozen. {len(candidates)} stored E3 docs enumerated; stratified panel {len(panel)} old docs both observers. Full census NOT promised. Compare exact reference and good native bytes first; only complete equal healthy pair eligible. Logical fault detected by a complete changed stream; abort/incomplete separate. No claim of observation impossibility from finite no-hit. 4GiB AS, 8s child, 45s compile, 220s aggregate mutation budget after baseline, one heavy run/build locked at a time; record all unrun rows. Exact set cover on completed measured panel only, with unobserved remainder.\n')
for n in ['FAULTS.json','STORED.json','FREEZE.md']:
 print(n,hashlib.sha256((D/n).read_bytes()).hexdigest())
