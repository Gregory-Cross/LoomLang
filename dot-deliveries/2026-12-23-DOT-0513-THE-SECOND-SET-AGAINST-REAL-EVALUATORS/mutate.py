import pathlib,sys,json,hashlib,subprocess,os,fcntl,time,importlib.util
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';b=q/'build';pref=q.parent/'loom-workshop-r5/prefix';opt=pref/'bin/ocamlopt';sha=lambda b:hashlib.sha256(b).hexdigest()
lock=open(q.parent/'loom-workshop-r5/build.lock','a');env={**os.environ,'PATH':str(opt.parent)+':'+os.environ['PATH']}
orig=(q/'prepared/staged/program.ml').read_text()
patches=[
(1,'let n = Option.get index in','let n = Option.get index in\n            let n = if Fault.which=1 && arity>6 && n>0 then n-1 else n in'),
(7,'let n = if Fault.which=1 && arity>6 && n>0 then n-1 else n in','let n = if Fault.which=1 && arity>6 && n>0 then n-1 else if Fault.which=7 && arity>32 && n>=arity/2 then arity/2-1 else n in'),
(2,'n := (!n lsl 1) lor (if digit then 1 else 0)','n := ((!n lsl 1) lor (if digit then 1 else 0)); if Fault.which=2 then n := !n land 255'),
(3,'if Fault.which=2 then n := !n land 255','if Fault.which=2 then n := !n land 255 else if Fault.which=3 then n := !n land 65535'),
(4,'| Tuple_node j -> j | _ -> assert false in\n          let index, reads','| Tuple_node j -> if Fault.which=4 && j>16 then 16 else j | _ -> assert false in\n          let index, reads'),
(5,'w.number <- w.number+1; Formed w.number','w.number <- w.number+1; if Fault.which=5 && w.number>=1000 then w.number <- w.number mod 1000; Formed w.number'),
(6,'if Fault.which=5 && w.number>=1000 then w.number <- w.number mod 1000;','if Fault.which=5 && w.number>=1000 then w.number <- w.number mod 1000; if Fault.which=6 && w.number>=100000 then w.number <- w.number mod 100000;'),
(8,'if (((j) < (0))) then 1,Json.Null','if j<0 || (Fault.which=8 && a>6 && j=0) then 1,Json.Null'),
(9,'carry := cell lsr 1;','carry := if Fault.which=9 && m>66 && index=m-1 then 0 else cell lsr 1;'),
(10,'let target = scheduled definition occurrence visit false in','let target = if Fault.which=10 then None else scheduled definition occurrence visit false in'),
(11,'match List.assoc binder env.bindings with','match (if Fault.which=11 && List.length env.bindings>11 then snd (List.hd env.bindings) else List.assoc binder env.bindings) with'),
(12,'w.activation_id <- w.activation_id+1;','w.activation_id <- w.activation_id+1; if Fault.which=12 && w.activation_id>1000 then w.activation_id <- w.activation_id mod 1000;'),
# previously uncaught 0497 families additional actual patches
(106,'else Nat.add total (Nat.of_int 2), Nat.of_int 2','else Nat.add total (Nat.of_int (if Fault.which=106 && Nat.compare total (Nat.of_int 66)>0 then 3 else 2)), Nat.of_int 2'),
(107,'perform [] (Nat.add (Nat.of_int amount) Nat.one, Nat.zero) false [obj header] wrong','perform [] (Nat.add (Nat.of_int amount) (if Fault.which=107 && amount>66 then Nat.of_int 2 else Nat.one), Nat.zero) false [obj header] wrong'),
(110,'if (((!borrow) = (1))) then 1, true','if !borrow=1 && not (Fault.which=110 && max a b>66) then 1,true'),
(111,'if (((a) < (b))) then 0 else 2','if a<b then (if Fault.which=111 && max a b>66 then 2 else 0) else 2'),
(115,'then Either (m + 1, m + 1) else Either (m, m + 1)','then Either (m + 1, m + 1) else Either (m, if Fault.which=115 && m>66 then m else m+1)'),
]
new=orig;valid=[]
for n,x,y in patches:
 if new.count(x)==1:new=new.replace(x,y);valid.append((n,x,y))
 else:print('NOT BUILT ambiguous anchor',n,new.count(x),flush=True)
(d/'MUTATIONS.json').write_text(json.dumps([dict(fault=n,old=x,new=y) for n,x,y in valid],indent=2)+'\n')
def cc(*args):subprocess.run([str(opt),*args],cwd=b,env=env,capture_output=True,check=True,timeout=60)
mods=['compat','nat','json','json_in','probe_switch','core','resolved_graph','arithmetic','fault','program','admission','driver']
suitepath=q/'inputs/compiler/m2/editions/E3/tests/run.py';spec=importlib.util.spec_from_file_location('suite',suitepath);suite=importlib.util.module_from_spec(spec);spec.loader.exec_module(suite);data=suite.load()
old=next((q/'inputs/dot-deliveries').glob('*0510*'))/'second-set'
rows=json.loads((d/'HEALTHY.json').read_text())
prior=list(map(json.loads,(old/'prior-wire.jsonl').read_text().splitlines()))
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 (b/'program.ml').write_text(new);(b/'fault.ml').write_text('let which = 0\n');cc('-opaque','-c','fault.ml')
 for m in ('program','admission','driver'):cc('-open','Compat','-c',m+'.ml')
finally:fcntl.flock(lock,fcntl.LOCK_UN)
for n,_,_ in valid:
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  (b/'fault.ml').write_text('let which = '+str(n)+'\n');cc('-opaque','-c','fault.ml');cc('-o','mutant',*[m+'.cmx' for m in mods]);im=sha((b/'mutant').read_bytes())
  result={'fault':n,'image_sha256':im,'frozen':{},'second':{},'prior':{}}
  deadline=time.monotonic()+50
  for r in data['expected']:
   name=r['name'];raw=data['documents'][name][:-1]
   for o,w in r['answers'].items():
    if time.monotonic()>deadline:break
    got=suite.ask_evaluator(str(b/'mutant'),raw,o)
    result['frozen'][name+':'+o]=('NOT RUN' if got[0]=='none' else 'different' if suite.judge(w,data['records'].get((name,o)),got,suite.due_words(w),[]) else 'same')
   if time.monotonic()>deadline:break
  for group,rr in [('second',rows),('prior',prior)]:
   for r in rr:
    raw=(old/'documents'/f'{r["name"]}.json').read_bytes()[:-1]
    for o,w in r['answers'].items():
     got=suite.ask_evaluator(str(b/'mutant'),raw,o)
     result[group][r['name']+':'+o]='NOT RUN' if got[0]=='none' else 'different' if sha(got[1])!=w['sha256'] or got[0]!=w['exit'] or got[2] else 'same'
  with (d/'RESULTS.jsonl').open('a') as f:f.write(json.dumps(result)+'\n')
  print(n,len(result['frozen']),sum(v=='different' for v in result['frozen'].values()),sum(v=='different' for v in result['second'].values()),sum(v=='different' for v in result['prior'].values()),flush=True)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
