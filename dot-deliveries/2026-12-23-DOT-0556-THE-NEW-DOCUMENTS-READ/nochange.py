import pathlib,hashlib,json,csv,sys,subprocess,fcntl,resource,shutil,os,collections,time
r=pathlib.Path(sys.argv[1]);srcbuild=pathlib.Path(sys.argv[2]);ref=srcbuild/'evaluator';p=next(r.glob('inputs/cloud-deliveries/*what-tests-miss'))
draw=[json.loads(l) for l in (p/'results/drawn-ml.jsonl').read_text().splitlines()]
judge=json.loads((p/'tools/judged_ml.json').read_text())
# source-based choices before testing; extra independent start where role exercised.
targets={
 'case 7':['sub-work','add-shared'],'case 13':['lexical-scope','let-missing'],'case 19':['refuses-a-reading','missing-W'],'case 29':['rule-unmatched','B14-live'],
 'case 36':['analysis-arm-cut','analysis-open-cut'],'case 39':['ruled-work-cut','rule-unmatched'],
 'order 14':['analysis-arm-cut','div-funded'],'order 19':['div-funded','add-shared'],'order 33':['analysis-open-cut','ruled-work-cut'],
 'order 37':['rule-unmatched','analysis-arm-cut'],'order 46':['sub-work','positive-shl-cert'],'order 79':['two-grounds','missing-W','branch-twice-of-choice-declared-twice']}
docs={}
folder=r/'work/compiler/m2/editions/E4/tests'
for file,setfile in [(folder/'starts.jsonl',folder/'SET.tsv'),(r/'work/final-added-starts.jsonl',r/'work/added-set.tsv')]:
 rows=list(csv.DictReader(setfile.open(),delimiter='\t'));bs=file.read_bytes().split(b'\n')[:-1]
 for x,b in zip(rows,bs):docs[x['name']]=b+b'\n'
for pth in (r/'delivery/thirty-starts').glob('*.json'):docs[pth.stem]=pth.read_bytes()
build=r/'mutant-build';shutil.copytree(srcbuild,build)
baseline=(build/'program.ml').read_text()
h=lambda b:hashlib.sha256(b).hexdigest()
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
env=os.environ.copy();env['PATH']=str(r.parent/'loom-workshop-r5/prefix/bin')+os.pathsep+env['PATH']
mods=['compat','nat','json','json_in','probe_switch','core','resolved_graph','arithmetic','program','admission','driver']
results=[];t=time.monotonic()
with open(r.parent/'loom-workshop-r5/build.lock','w') as lock:
 for key,extra in targets.items():
  x=next(y for y in draw if y['cls']+' '+str(y['n'])==key);assert judge[key][0]=='nothing changes'
  old,new=x['old'],x['new'];row=dict(fault=key,source=x['file'],old=old,new=new,source_sha=h(baseline.encode()),claims=judge[key],runs=[])
  if x['file']!='program.ml' or baseline.count(old)!=1:row['status']='NOT RUN: source snippet not unique';results.append(row);continue
  mutated=baseline.replace(old,new,1);(build/'program.ml').write_text(mutated);row['mutant_source_sha']=h(mutated.encode())
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:
   logs=[];ok=True
   for cmd in [['ocamlopt','-open','Compat','-c','program.ml'],['ocamlopt','-open','Compat','-c','admission.ml'],['ocamlopt','-open','Compat','-c','driver.ml'],['ocamlopt','-o','mutant']+[m+'.cmx' for m in mods]]:
    c=subprocess.run(cmd,cwd=build,env=env,capture_output=True,timeout=120,preexec_fn=cap);logs.append(dict(exit=c.returncode,diagnostic_sha=h(c.stderr)))
    if c.returncode:ok=False;break
  except subprocess.TimeoutExpired:ok=False;logs.append({'timeout':True})
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
  row['build']=logs
  if not ok:row['status']='NOT RUN: build failed';results.append(row);print(key,row['status'],flush=True);continue
  row['exe_sha']=h((build/'mutant').read_bytes())
  names=list(dict.fromkeys((x.get('reached')or{}).get('e4',[])[:3]+extra))
  for name in names:
   if name not in docs:continue
   b=docs[name]
   try:de=json.loads(b);k=de.get('batch','x')+'/'+de.get('start',name)
   except Exception:k='x/'+name
   for o in ('ordinary','linked-exact'):
    fcntl.flock(lock,fcntl.LOCK_EX)
    try:
     def go(exe):
      try:
       z=subprocess.run([str(exe),k,o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=12,preexec_fn=cap)
       return [z.returncode,len(z.stdout),h(z.stdout),h(z.stderr)]
      except subprocess.TimeoutExpired:return ['timeout',0,'','']
     a,c=go(ref),go(build/'mutant')
    finally:fcntl.flock(lock,fcntl.LOCK_UN)
    status='record-difference' if a[:3]!=c[:3] and a[0] in (0,2) and c[0] in (0,2) else 'incomplete' if a[0] not in (0,2) or c[0] not in (0,2) else 'words-only' if a[3]!=c[3] else 'same'
    row['runs'].append(dict(name=name,observer=o,start_sha=h(b),healthy=a,mutant=c,status=status))
  row['status']='tested';results.append(row);print(key,collections.Counter(q['status'] for q in row['runs']),flush=True)
  (r/'work/nochange-results.json').write_text(json.dumps(results,indent=2)+'\n')
print('done',len(results),'seconds',round(time.monotonic()-t,2))
