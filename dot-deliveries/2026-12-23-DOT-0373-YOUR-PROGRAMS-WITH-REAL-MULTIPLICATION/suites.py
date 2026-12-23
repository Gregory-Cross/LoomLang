"""Replay only hash-matching sealed workshop fixture dependencies."""
import pathlib,sys,subprocess,json,hashlib,importlib.util,time
Q=pathlib.Path(sys.argv[1]);repo=sys.argv[2];old=sys.argv[3];new=sys.argv[4]
base='3208040f034c5e68302cc7f29de4a9c4fd25dd5a'
bound=next((Q/'inputs').rglob('DEPENDENCIES.json'))
stage=Q/'suite-fixtures';stage.mkdir(exist_ok=True)
deps=[];missing=[]
for e in json.loads(bound.read_text())['files']:
 p=e['path']
 if not p.startswith('reference/ocaml/') or '/src/' in p or not p.endswith('.json'):continue
 b=subprocess.check_output(['git','--git-dir='+repo,'show',base+':'+p]);h=hashlib.sha256(b).hexdigest()
 if h!=e['sha256'] or len(b)!=e['bytes']:missing.append(p);continue
 dst=stage/p.removeprefix('reference/ocaml/');dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b);deps.append(dict(path=p,sha256=h,bytes=len(b),commit=base))
(Q/'suite-bindings.json').write_text(json.dumps({'files':deps,'missing':missing},indent=2)+'\n')
p=Q/'inputs/reference/ocaml/run.py';spec=importlib.util.spec_from_file_location('run',p);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r);r.HERE=stage.resolve()
exp={s['suite']:s for s in json.loads(next((Q/'inputs').rglob('SUITES-SUMMARY.json')).read_text())['suites']}
for suite,(arggen,n) in r.SUITES.items():
 if len(sys.argv)>5 and suite!=sys.argv[5]:continue
 h=[hashlib.sha256(),hashlib.sha256()];size=[0,0];count=0;diff=[];bad=[]
 try:
  args=list(arggen({}))
 except Exception as e:
  print(json.dumps(dict(suite=suite,status='NOT RUN',reason=type(e).__name__)),flush=True);continue
 for key,obs,*tail in args:
  for o in obs:
   count+=1; captures=[]
   for j,e in enumerate((old,new)):
    try:
     x=subprocess.run([e,key,o,*tail],capture_output=True,timeout=12)
     captures.append((x.returncode,x.stdout,x.stderr));h[j].update(x.stdout);size[j]+=len(x.stdout)
     if len(x.stdout)>64*1024*1024 or len(x.stderr)>64*1024*1024:bad.append([key,o,j,'stream-cap'])
    except subprocess.TimeoutExpired: captures.append(None);bad.append([key,o,j,'timeout'])
   if captures[0]!=captures[1]:diff.append([key,o])
   if any(c is None or c[0]!=0 or c[2] for c in captures):bad.append([key,o,'noncomplete'])
 want=exp[suite]
 print(json.dumps(dict(suite=suite,count=count,expected=n,bytes=size,sha=[x.hexdigest() for x in h],expected_sha=want['expected_sha256'],both_match=all(x.hexdigest()==want['expected_sha256'] and b==want['expected_bytes'] for x,b in zip(h,size)) and count==n and not bad, differences=diff,issues=bad)),flush=True)
