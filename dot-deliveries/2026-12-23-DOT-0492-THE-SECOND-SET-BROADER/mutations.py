import pathlib,sys,json,hashlib,subprocess,os,fcntl,time,importlib.util
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';b=q/'build';pref=q.parent/'loom-workshop-r5/prefix';opt=pref/'bin/ocamlopt';sha=lambda b:hashlib.sha256(b).hexdigest()
lock=open(q.parent/'loom-workshop-r5/build.lock','a');env={**os.environ,'PATH':str(opt.parent)+':'+os.environ['PATH']}
orig=(q/'prepared/staged/program.ml').read_text()
patches=[
(1,'F01','let size = Nat.bits (Nat.of_int arity) in','let size = Nat.bits (Nat.of_int (if Fault.which=1 && arity>8 then arity+16 else arity)) in'),
(2,'F02','if arity = 0 || Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0','if (Fault.which=2 && arity>8) || arity = 0 || Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0'),
(3,'F03','let inside = match index with Some n -> n < arity | None -> false in','let inside = match index with Some n -> n < arity && (Fault.which<>3 || n<8) | None -> false in'),
(4,'F04','let work = Nat.add (Nat.add (Nat.of_int amount) (Nat.of_int width)) Nat.one in','let work = Nat.add (Nat.add (Nat.of_int amount) (Nat.of_int width)) (if Fault.which=4 && width>66 then Nat.of_int 2 else Nat.one) in'),
(5,'F05','let _loom_ord5_286342_0 = (Nat.add total (Nat.of_int (j + 1))) in','let _loom_ord5_286342_0 = (Nat.add total (Nat.of_int (j + 1 + (if Fault.which=5 && j>8 then 1 else 0)))) in'),
(6,'F06','else Nat.add total (Nat.of_int 2), Nat.of_int 2','else Nat.add total (Nat.of_int (if Fault.which=6 && Nat.compare total (Nat.of_int 66)>0 then 3 else 2)), Nat.of_int 2'),
(7,'IR06','let inside = match index with Some n -> n < arity && (Fault.which<>3 || n<8) | None -> false in','let inside = match index with Some n -> (if Fault.which=7 then n<=arity else n<arity) && (Fault.which<>3 || n<8) | None -> false in'),
(8,'F07','perform [] (Nat.add (Nat.of_int amount) Nat.one, Nat.zero) false [obj header] wrong','perform [] (Nat.add (Nat.of_int amount) (if Fault.which=8 && amount>66 then Nat.of_int 2 else Nat.one), Nat.zero) false [obj header] wrong'),
]
new=orig
for n,k,x,y in patches:
 assert new.count(x)==1,(k,new.count(x));new=new.replace(x,y)
(d/'MUTATIONS.json').write_text(json.dumps([dict(id=n,family=k,old=x,new=y) for n,k,x,y in patches],indent=2)+'\n')
def cc(*args):subprocess.run([str(opt),*args],cwd=b,env=env,capture_output=True,check=True,timeout=60)
mods=['compat','nat','json','json_in','probe_switch','core','resolved_graph','arithmetic','fault','program','admission','driver']
suitepath=q/'inputs/compiler/m2/editions/E3/tests/run.py';spec=importlib.util.spec_from_file_location('suite',suitepath);suite=importlib.util.module_from_spec(spec);spec.loader.exec_module(suite);data=suite.load()
p=d/'second-set';rows=[json.loads(l) for l in (p/'expected.jsonl').read_text().splitlines()]
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 (b/'program.ml').write_text(new);(b/'fault.ml').write_text('let which = 0\n');cc('-opaque','-c','fault.ml')
 for m in ('program','admission','driver'):cc('-open','Compat','-c',m+'.ml')
finally:fcntl.flock(lock,fcntl.LOCK_UN)
for n,k,_,_ in patches:
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  (b/'fault.ml').write_text('let which = '+str(n)+'\n');cc('-opaque','-c','fault.ml');cc('-o','mutant',*[m+'.cmx' for m in mods]);im=sha((b/'mutant').read_bytes())
  result={'id':n,'family':k,'image_sha256':im,'frozen':{},'second':{}}
  deadline=time.monotonic()+45
  for r in data['expected']:
   name=r['name'];raw=data['documents'][name]
   for o,w in r['answers'].items():
    if time.monotonic()>deadline:break
    got=suite.ask_evaluator(str(b/'mutant'),raw,o)
    result['frozen'][name+':'+o]=('different' if suite.judge(w,data['records'].get((name,o)),got,suite.due_words(w),[]) else 'same')
   if time.monotonic()>deadline:break
  for r in rows:
   raw=(p/'documents'/f'{r["name"]}.json').read_bytes()[:-1];doc=json.loads(raw)
   for o,w in r['answers'].items():
    try:
     x=subprocess.run([str(b/'mutant'),doc['batch']+'/'+doc['start'],o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
     result['second'][r['name']+':'+o]='different' if sha(x.stdout)!=w['sha256'] or x.returncode!=w['exit'] or x.stderr else 'same'
    except subprocess.TimeoutExpired:result['second'][r['name']+':'+o]='TIMEOUT'
  with (d/'MUTATION-RESULTS.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
  print(k,len(result['frozen']),sum(v=='different' for v in result['frozen'].values()),sum(v=='different' for v in result['second'].values()),flush=True)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
