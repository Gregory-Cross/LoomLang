import pathlib,sys,json,hashlib,subprocess,os,fcntl,time,difflib
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';b=q/'build';pref=q.parent/'loom-workshop-r5/prefix';opt=pref/'bin/ocamlopt';sha=lambda b:hashlib.sha256(b).hexdigest()
lock=open(q.parent/'loom-workshop-r5/build.lock','a');env={**os.environ,'PATH':str(opt.parent)+':'+os.environ['PATH']}
original=(q/'prepared/staged/program.ml').read_text()
patches=[
(201,'IR01','(((a) >= (2)))\n    then Either','(((a) >= (if Fault.which = 201 then 1 else 2)))\n    then Either'),
(202,'IR02','then Range (1, a)\n    else Either','then Range (1, if Fault.which = 202 then a-1 else a)\n    else Either'),
(204,'IR04','refuse "work" check quoted view\n    in','refuse (if Fault.which = 204 && pair_check && Nat.compare qc bc > 0 then "construction" else "work") check quoted view\n    in'),
(207,'IR07','Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0','Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > (if Fault.which=207 then -1 else 0)'),
(208,'IR08','let value = Core.value (string_of_int arity) in','let value = Core.value (string_of_int (if Fault.which=208 then List.length (List.sort_uniq compare (List.init arity (fun n -> slot_of first (n+1)))) else arity)) in'),
(209,'IR09','(Nat.add total (Nat.of_int width)) empty rest)','(if Fault.which=209 && kind="tuple" && List.exists (fun (_,p) -> p.reference=o.reference) reversed then total else Nat.add total (Nat.of_int width)) empty rest)'),
]
new=original
for n,k,x,y in patches:
 assert new.count(x)==1,(k,new.count(x));new=new.replace(x,y)
(d/'HELDOUT.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),new.splitlines(True),fromfile='baseline/program.ml',tofile='heldout/program.ml')))
(d/'HELDOUT-CATALOG.json').write_text(json.dumps([dict(id=n,reader=k,old=x,new=y) for n,k,x,y in patches],indent=2)+'\n')
(d/'HELDOUT-FREEZE.sha256').write_text('\n'.join(sha((d/f).read_bytes())+'  '+f for f in ['HELDOUT-FREEZE.md','HELDOUT.patch','HELDOUT-CATALOG.json','INDEPENDENT-READER.md'])+'\n')
def cc(*args):subprocess.run([str(opt),*args],cwd=b,env=env,capture_output=True,check=True,timeout=60)
mods=['compat','nat','json','json_in','probe_switch','core','resolved_graph','arithmetic','fault','program','admission','driver']
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 (b/'program.ml').write_text(new);(b/'fault.ml').write_text('let which = 0\n');cc('-opaque','-c','fault.ml')
 for m in ('program','admission','driver'):cc('-open','Compat','-c',m+'.ml')
finally:fcntl.flock(lock,fcntl.LOCK_UN)
p=d/'second-set';rows=[json.loads(l) for l in (p/'expected.jsonl').read_text().splitlines() if l]
for n,k,_,_ in patches:
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  (b/'fault.ml').write_text('let which = '+str(n)+'\n');cc('-opaque','-c','fault.ml');cc('-o','mutant',*[m+'.cmx' for m in mods]);im=sha((b/'mutant').read_bytes())
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 result={'id':n,'reader_rule':k,'image_sha256':im,'observations':[]}
 for r in rows:
  raw=(p/'documents'/f'{r["name"]}.json').read_bytes()[:-1];doc=json.loads(raw)
  for o,w in r['answers'].items():
   try:
    x=subprocess.run([str(b/'mutant'),doc['batch']+'/'+doc['start'],o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
    h=sha(x.stdout);result['observations'].append(dict(name=r['name'],observer=o,exit=x.returncode,sha256=h,bytes=len(x.stdout),different=h!=w['sha256'] or x.returncode!=w['exit']))
   except subprocess.TimeoutExpired:result['observations'].append(dict(name=r['name'],observer=o,status='TIMEOUT'))
 with (d/'HELDOUT-RESULTS.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
 print(k,sum(x.get('different',False) for x in result['observations']),flush=True)
