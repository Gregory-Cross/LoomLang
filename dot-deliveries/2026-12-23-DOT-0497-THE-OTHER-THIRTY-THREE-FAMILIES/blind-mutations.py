import pathlib,sys,json,hashlib,subprocess,os,fcntl,time,importlib.util
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';b=q/'buildblind';pref=q.parent/'loom-workshop-r5/prefix';opt=pref/'bin/ocamlopt';sha=lambda b:hashlib.sha256(b).hexdigest()
lock=open(q.parent/'loom-workshop-r5/build.lock','a');env={**os.environ,'PATH':str(opt.parent)+':'+os.environ['PATH']}
orig=(q/'prepared/staged/program.ml').read_text()
patches=[(1, 'if (((!carry) = (1))) then keep m 1;', 'if Fault.which<>1 && !carry=1 then keep m 1;'), (1, 'm + !carry, false', 'm + (if Fault.which=1 then 0 else !carry), false'), (3, 'let scan a b read keep =\n    let borrow', 'let scan a b read keep =\n    let a,b,read = if Fault.which=3 then b,a,(fun p i -> read (3-p) i) else a,b,read in\n    let borrow'), (4, 'let compare_bits ~a ~b read =\n    if (((a) <> (b))) then', 'let compare_bits ~a ~b read =\n    let a,b = if Fault.which=4 then min a b,min a b else a,b in\n    if a<>b then'), (5, 'if (((j) < (0))) then 1,Json.Null', 'if (if Fault.which=5 then j>=a else j<0) then 1,Json.Null'), (5, 'then visit (j-1)', 'then visit (if Fault.which=5 then j+1 else j-1)'), (5, 'let order,difference = visit (a-1)', 'let order,difference = visit (if Fault.which=5 then 0 else a-1)'), (6, 'then 1,Json.Null', 'then (if Fault.which=6 then 0 else 1),Json.Null'), (8, 'let n = Option.get index in', 'let n = (if Fault.which=8 then max 0 (Option.get index - 1) else Option.get index) in'), (22, 'attempt 0 [] rules', 'attempt 0 [] (if Fault.which=22 then List.rev rules else rules)'), (23, '| None -> head (position + 1) later others rest', '| None -> if Fault.which=23 then None else head (position + 1) later others rest'), (24, '| Tuple_node 0 -> None\n                     | _ -> Some', '| Tuple_node 0 -> None\n                     | _ when Fault.which=24 -> None\n                     | _ -> Some')]
new=orig;valid=[]
for n,x,y in patches:
 if new.count(x)==1:
  new=new.replace(x,y);valid.append((n,x,y))
 else:print('NOT BUILT ambiguous anchor',n,new.count(x),flush=True)
(d/'BLIND-MUTATIONS.json').write_text(json.dumps([dict(family=f'I{n:02}',old=x,new=y) for n,x,y in valid],indent=2)+'\n')
def cc(*args):subprocess.run([str(opt),*args],cwd=b,env=env,capture_output=True,check=True,timeout=60)
mods=['compat','nat','json','json_in','probe_switch','core','resolved_graph','arithmetic','fault','program','admission','driver']
suitepath=q/'inputs/compiler/m2/editions/E3/tests/run.py';spec=importlib.util.spec_from_file_location('suite',suitepath);suite=importlib.util.module_from_spec(spec);spec.loader.exec_module(suite);data=suite.load()
p=d/'second-set';rows=[json.loads(l) for l in (p/'expected.jsonl').read_text().splitlines()]
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 (b/'program.ml').write_text(new);(b/'fault.ml').write_text('let which = 0\n');cc('-opaque','-c','fault.ml')
 for m in ('program','admission','driver'):cc('-open','Compat','-c',m+'.ml')
finally:fcntl.flock(lock,fcntl.LOCK_UN)
for n in sorted(set(n for n,_,_ in valid)) :
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  (b/'fault.ml').write_text('let which = '+str(n)+'\n');cc('-opaque','-c','fault.ml');cc('-o','mutant',*[m+'.cmx' for m in mods]);im=sha((b/'mutant').read_bytes())
  result={'family':f'I{n:02}','image_sha256':im,'frozen':{},'second':{}}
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
  with (d/'BLIND-RESULTS.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
  print(n,len(result['frozen']),sum(v=='different' for v in result['frozen'].values()),sum(v=='different' for v in result['second'].values()),flush=True)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
