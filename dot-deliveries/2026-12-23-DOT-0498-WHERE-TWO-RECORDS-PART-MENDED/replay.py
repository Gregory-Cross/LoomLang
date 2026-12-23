import pathlib,sys,json,hashlib,subprocess,os,shutil,time,fcntl,importlib.util,resource
q=pathlib.Path(sys.argv[1]).resolve();root=q.parent; src=q/'prepared/staged'; d=q/'delivery'; b=q/'mutbuild';prefix=root/'loom-workshop-r5/prefix';opt=prefix/'bin/ocamlopt';prior=next((q/'inputs/dot-deliveries').glob('*0483*'))
sys.path.insert(0,str(prior));import mutations
def loadmod(name,p):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
tool=loadmod('diff',d/'record-diff.py');suite=loadmod('sealed',q/'inputs/compiler/m2/editions/E3/tests/run.py');data=suite.load()
sha=lambda b:hashlib.sha256(b).hexdigest()
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));lock=open(root/'loom-workshop-r5/build.lock','a')
def cc(*args):
 r=subprocess.run([str(opt),*args],cwd=b,timeout=30,env={**os.environ,'PATH':str(prefix/'bin')+':'+os.environ['PATH']},stdout=subprocess.PIPE,stderr=subprocess.PIPE);assert r.returncode==0,r.stderr.decode()[:300]
shutil.copytree(q/'build',b)
original=(src/'program.ml').read_text();new=original
for i,x in mutations.DIRECT.items():
 if x is None:continue
 old,repl,_=x;assert new.count(old)==1,(i,new.count(old));new=new.replace(old,repl)
for needle in ['Json.add_to_buffer buffer record','Json.add_to_buffer b record']:
 assert new.count(needle)==1;new=new.replace(needle,needle.rsplit(' ',1)[0]+' (Fault.apply record)')
assert sha(new.encode())==(prior/'PROGRAM-VARIANT.sha256').read_text().strip()
(b/'program.ml').write_text(new);(b/'fault.mli').write_text('val which : int\nval apply : Json.t -> Json.t\n');(b/'fault.ml').write_text('let which = 0\n'+mutations.code())
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 cc('-c','fault.mli');cc('-opaque','-c','fault.ml')
 for m in ['program','admission','driver']:cc('-open','Compat','-c',m+'.ml')
finally:fcntl.flock(lock,fcntl.LOCK_UN)
cases={r['name']:r for r in data['expected']};catalog={r['id']:r for r in json.loads((prior/'MUTATION-CATALOG.json').read_text())}
out=d/'REPLAY.jsonl';tmp=q/'work';blind=tmp/'blind';blind.mkdir(exist_ok=True)
t=time.monotonic();k=0
for row in map(json.loads,(prior/'TESTS.jsonl').read_text().splitlines()):
 n=row['id'];name=row.get('first_different')
 if not name or n==0 or time.monotonic()-t>240:continue
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  fault='let which = '+str(n)+'\n'+mutations.code();assert sha(fault.encode())==row['fault_source_sha256'];(b/'fault.ml').write_text(fault);cc('-opaque','-c','fault.ml')
  cc('-o','mutant','compat.cmx','nat.cmx','json.cmx','json_in.cmx','probe_switch.cmx','core.cmx','resolved_graph.cmx','arithmetic.cmx','fault.cmx','program.cmx','admission.cmx','driver.cmx')
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 raw=data['documents'][name];raw=raw.removesuffix(b'\n')
 obs='ordinary'
 for obs in suite.OBSERVERS:
  baseline=suite.ask_evaluator(str(q/'build/evaluator'),raw,obs);mutant=suite.ask_evaluator(str(b/'mutant'),raw,obs)
  if baseline[1]!=mutant[1]:break
 a,z=baseline[1],mutant[1];(tmp/'left').write_bytes(a);(tmp/'right').write_bytes(z)
 diff=tool.compare(json.loads(raw),tmp/'left',tmp/'right');want=cases[name]['answers'][obs]
 cat=catalog[n]; field=cat.get('field');path=diff.get('field','')
 target=field and field in path
 # Every pair must have verified whole baseline identity; actual wrong result differs.
 baseeq=sha(a)==want['sha256'] and baseline[0]==want['exit']
 rating='right' if target else 'near' if cat['kind']=='semantic' and diff.get('category')=='field' and diff.get('section','').find('E3-b')>=0 else 'misleading'
 if not baseeq or a==z:rating='not-scored'
 result=dict(place_score=bool(target),rule_score=bool(target or rating=='near'),cause_score=False,id=n,document=name,observer=obs,base_match=baseeq,source_sha256=sha(fault.encode()),image_sha256=sha((b/'mutant').read_bytes()),original_image_equal=sha((b/'mutant').read_bytes())==row['image_sha256'],reference_sha256=sha(a),other_sha256=sha(z),lengths=[len(a),len(z)],exit=[baseline[0],mutant[0]],line=diff.get('line'),field=diff.get('field'),section=diff.get('section'),category=diff['category'],rule=cat['rule'],rating=rating)
 with out.open('a') as f:f.write(json.dumps(result)+'\n')
 if False:
  p=blind/f'{k:02}';p.mkdir();(p/'start.json').write_bytes(raw);(p/'reference.jsonl').write_bytes(a);(p/'other.jsonl').write_bytes(z);k+=1
 print(n,rating,baseeq,flush=True)
