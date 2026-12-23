import pathlib,sys,json,hashlib,subprocess,os,fcntl,time,importlib.util
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';b=q/'build';pref=q.parent/'loom-workshop-r5/prefix';opt=pref/'bin/ocamlopt';sha=lambda b:hashlib.sha256(b).hexdigest()
lock=open(q.parent/'loom-workshop-r5/build.lock','a');env={**os.environ,'PATH':str(opt.parent)+':'+os.environ['PATH']}
orig=(q/'prepared/staged/program.ml').read_text()
patches=[
(1,'let size = Nat.bits (Nat.of_int arity) in','let size = Nat.bits (Nat.of_int (if Fault.which=1 && arity>8 then arity+16 else arity)) in'),
(2,'if arity = 0 || Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0','if (Fault.which=2 && arity>8) || arity = 0 || Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0'),
(3,'let inside = match index with Some n -> n < arity | None -> false in','let inside = match index with Some n -> n < arity && (Fault.which<>3 || n<8) | None -> false in'),
(4,'let work = Nat.add (Nat.add (Nat.of_int amount) (Nat.of_int width)) Nat.one in','let work = Nat.add (Nat.add (Nat.of_int amount) (Nat.of_int width)) (if Fault.which=4 && width>66 then Nat.of_int 2 else Nat.one) in'),
(5,'let _loom_ord5_286342_0 = (Nat.add total (Nat.of_int (j + 1))) in','let _loom_ord5_286342_0 = (Nat.add total (Nat.of_int (j + 1 + (if Fault.which=5 && j>8 then 1 else 0)))) in'),
(6,'else Nat.add total (Nat.of_int 2), Nat.of_int 2','else Nat.add total (Nat.of_int (if Fault.which=6 && Nat.compare total (Nat.of_int 66)>0 then 3 else 2)), Nat.of_int 2'),
(7,'perform [] (Nat.add (Nat.of_int amount) Nat.one, Nat.zero) false [obj header] wrong','perform [] (Nat.add (Nat.of_int amount) (if Fault.which=7 && amount>66 then Nat.of_int 2 else Nat.one), Nat.zero) false [obj header] wrong'),
(8,'carry := cell lsr 1;','carry := (if Fault.which=8 && m>66 && index=m-1 then 0 else cell lsr 1);'),
(9,'borrow := if (((cell) < (0))) then 1 else 0;','borrow := if Fault.which=9 && index=66 then 0 else if cell<0 then 1 else 0;'),
(10,'if (((!borrow) = (1))) then 1, true','if !borrow=1 && not (Fault.which=10 && max a b>66) then 1, true'),
(11,'if (((a) < (b))) then 0 else 2','if a<b then (if Fault.which=11 && max a b>66 then 2 else 0) else 2'),
(12,'if (((left) = (right))) then visit (j-1)','if left=right || (Fault.which=12 && a>66 && j<2) then visit (j-1)'),
(14,'let construction = Nat.of_int width in\n    fragment "SizePass"','let construction = Nat.of_int (if Fault.which=14 && width>66 then width-1 else width) in\n    fragment "SizePass"'),
(15,'then Either (m + 1, m + 1) else Either (m, m + 1)','then Either (m + 1, m + 1) else Either (m, if Fault.which=15 && m>66 then m else m+1)'),
(16,'let cell = left + right + !carry in','let cell = (if Fault.which=16 && index>66 then read 1 (index-1) else left) + right + !carry in'),
(18,'arguments_in_order suppliers env arguments 1 []','arguments_in_order suppliers env (if Fault.which=18 && List.length arguments>4 then List.rev arguments else arguments) 1 []'),
(20,'let outcome = head 1 rule.patterns arguments held_bodies in','let outcome = if Fault.which=20 && List.length rule.patterns>4 then head 1 (List.rev (List.tl (List.rev rule.patterns))) arguments held_bodies else head 1 rule.patterns arguments held_bodies in'),
(22,'| [sub] -> matches position (depth + 1) sub argument payload inside','| [sub] -> if Fault.which=22 && depth>6 then None else matches position (depth + 1) sub argument payload inside'),
(30,'let handle = List.hd s.offered in','let handle = List.hd (if Fault.which=30 && List.length s.offered>1 then List.rev s.offered else s.offered) in'),
]
new=orig;valid=[]
for n,x,y in patches:
 if new.count(x)==1:
  new=new.replace(x,y);valid.append((n,x,y))
 else:print('NOT BUILT ambiguous anchor',n,new.count(x),flush=True)
(d/'MUTATIONS.json').write_text(json.dumps([dict(family=f'F{n:02}',old=x,new=y) for n,x,y in valid],indent=2)+'\n')
def cc(*args):subprocess.run([str(opt),*args],cwd=b,env=env,capture_output=True,check=True,timeout=60)
mods=['compat','nat','json','json_in','probe_switch','core','resolved_graph','arithmetic','fault','program','admission','driver']
suitepath=q/'inputs/compiler/m2/editions/E3/tests/run.py';spec=importlib.util.spec_from_file_location('suite',suitepath);suite=importlib.util.module_from_spec(spec);spec.loader.exec_module(suite);data=suite.load()
p=d/'second-set';rows=[json.loads(l) for l in (p/'expected.jsonl').read_text().splitlines()]
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 (b/'program.ml').write_text(new);(b/'fault.ml').write_text('let which = 0\n');cc('-opaque','-c','fault.ml')
 for m in ('program','admission','driver'):cc('-open','Compat','-c',m+'.ml')
finally:fcntl.flock(lock,fcntl.LOCK_UN)
for n,_,_ in valid:
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  (b/'fault.ml').write_text('let which = '+str(n)+'\n');cc('-opaque','-c','fault.ml');cc('-o','mutant',*[m+'.cmx' for m in mods]);im=sha((b/'mutant').read_bytes())
  result={'family':f'F{n:02}','image_sha256':im,'frozen':{},'second':{}}
  deadline=time.monotonic()+45
  for r in data['expected']:
   name=r['name'];raw=data['documents'][name][:-1]
   for o,w in r['answers'].items():
    if time.monotonic()>deadline:break
    got=suite.ask_evaluator(str(b/'mutant'),raw,o)
    result['frozen'][name+':'+o]=('NOT RUN' if got[0]=='none' else 'different' if suite.judge(w,data['records'].get((name,o)),got,suite.due_words(w),[]) else 'same')
   if time.monotonic()>deadline:break
  for r in rows:
   raw=(p/'documents'/f'{r["name"]}.json').read_bytes()[:-1];doc=json.loads(raw)
   for o,w in r['answers'].items():
    try:
     x=subprocess.run([str(b/'mutant'),doc['batch']+'/'+doc['start'],o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
     result['second'][r['name']+':'+o]='different' if sha(x.stdout)!=w['sha256'] or x.returncode!=w['exit'] or x.stderr else 'same'
    except subprocess.TimeoutExpired:result['second'][r['name']+':'+o]='TIMEOUT'
  with (d/'MUTATION-RESULTS.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
  print(n,len(result['frozen']),sum(v=='different' for v in result['frozen'].values()),sum(v=='different' for v in result['second'].values()),flush=True)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
