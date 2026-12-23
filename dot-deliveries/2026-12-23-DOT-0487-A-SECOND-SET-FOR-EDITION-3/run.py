import pathlib,sys,json,hashlib,subprocess,os,fcntl,time,shutil,importlib.util,collections
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';b=q/'build';pref=q.parent/'loom-workshop-r5/prefix';opt=pref/'bin/ocamlopt';sha=lambda b:hashlib.sha256(b).hexdigest()
lock=open(q.parent/'loom-workshop-r5/build.lock','a')
env={**os.environ,'PATH':str(opt.parent)+':'+os.environ['PATH']}
def cc(*args):
 r=subprocess.run([str(opt),*args],cwd=b,env=env,capture_output=True,timeout=60)
 if r.returncode:raise RuntimeError(r.stderr.decode('utf8','replace')[:1000].replace(str(q),'card-local'))
def addfile(p,row):
 with p.open('a') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
sp=importlib.util.spec_from_file_location('suite',q/'inputs/compiler/m2/editions/E3/tests/run.py');suite=importlib.util.module_from_spec(sp);sp.loader.exec_module(suite);data=suite.load()
def purchase(exe,raw,o):
 try:
  x=json.loads(raw);r=subprocess.run([str(exe),x['batch']+'/'+x['start'],o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
  rr=dict(exit=r.returncode,bytes=len(r.stdout),digest=sha(r.stdout),stderr_sha256=sha(r.stderr))
  try:
   rows=[json.loads(l) for l in r.stdout.splitlines()];rr['result']=rows[-1]['projection']['result'];settled=next(i['settled'] for i in reversed(rows) if i.get('kind')=='private-event');rr['paid']=[x['grant']['W']-settled[0],x['grant']['C']-settled[1]]
  except (KeyError,StopIteration,ValueError,IndexError):rr['result']='noncomplete'
  return rr
 except subprocess.TimeoutExpired:return {'status':'TIMEOUT'}
def rawfile(name):return (d/'second/documents'/f'{name}.json').read_bytes().rstrip(b'\n')
pred=json.loads((d/'second/predictions.json').read_text());baseline={}
for x in pred:
 ans={}
 for o in suite.OBSERVERS:
  v=purchase(b/'evaluator',rawfile(x['name']),o);v['matches_page']=v.get('result')==x['expected'] and v.get('paid')==x['paid'];ans[o]=v
 baseline[x['name']]=ans;addfile(d/'WITNESS-BASELINE.jsonl',dict(name=x['name'],answers=ans))
print('witness baseline',sum(x['matches_page'] for a in baseline.values() for x in a.values()),flush=True)
# baseline sealed panel first
def full(exe,n):
 start=time.monotonic();c=collections.Counter();diff=[];h=hashlib.sha256();docs=0
 for r in data['expected']:
  if time.monotonic()-start>40:break
  raw=data['documents'][r['name']].rstrip(b'\n');bad=False
  for o in suite.OBSERVERS:
   got=suite.ask_evaluator(str(exe),raw,o);want=r['answers'][o];words=suite.due_words(want);code,stdout,msg=got
   try:wrong=suite.judge(want,data['records'].get((r['name'],o)),got,words,[])
   except Exception as e:wrong=type(e).__name__
   end=suite.ending(*got);status='INCOMPLETE' if code in ('none',-9,-15) or end=='no whole record' and code==0 else ('DIFFERENT' if wrong else 'EQUAL')
   c[status]+=1;bad|=status!='EQUAL';h.update(json.dumps([r['name'],o,status,sha(stdout),len(stdout),str(code),sha(msg.encode()),end],separators=(',',':')).encode()+b'\n')
  docs+=1
  if bad:diff.append(r['name'])
 return dict(id=n,docs=docs,counts=dict(c),diff_docs=diff,digest=h.hexdigest(),seconds=time.monotonic()-start)
row=full(b/'evaluator',0);addfile(d/'TESTS.jsonl',row);print('baseline',row['counts'],flush=True)
assert row['docs']==434 and row['counts']=={'EQUAL':868}
# build instrumented source
shutil.copyfile(q/'program-mutant.ml',b/'program.ml');(b/'fault.mli').write_text('val which : int\n');(b/'fault.ml').write_text('let which = 0\n')
fcntl.flock(lock,fcntl.LOCK_EX)
try:
 cc('-c','fault.mli');cc('-opaque','-c','fault.ml')
 for m in ['program','admission','driver']:cc('-open','Compat','-c',m+'.ml')
finally:fcntl.flock(lock,fcntl.LOCK_UN)
mods=['compat','nat','json','json_in','probe_switch','core','resolved_graph','arithmetic','fault','program','admission','driver']
started=time.monotonic()
for x in json.loads((d/'CATALOG.json').read_text()):
 if time.monotonic()-started>780:break
 n=x['id'];fault='let which = '+str(n)+'\n';fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  (b/'fault.ml').write_text(fault);cc('-opaque','-c','fault.ml');cc('-o','mutant',*[m+'.cmx' for m in mods]);image=sha((b/'mutant').read_bytes())
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 row=full(b/'mutant',n);row.update(image_sha256=image,selector_sha256=sha(fault.encode()),family=x['family'],edge=x['edge'])
 name=x['family'].split('-')[0]+'-'+str(x['edge']); ans={}
 for o in suite.OBSERVERS:
  a=purchase(b/'mutant',rawfile(name),o);a['differs']=a.get('digest')!=baseline[name][o].get('digest');ans[o]=a
 row['witness']=dict(name=name,answers=ans);addfile(d/'TESTS.jsonl',row);print(n,row['counts'],[a['differs'] for a in ans.values()],flush=True)
