import pathlib,sys,subprocess,json,hashlib,importlib.util
Q=pathlib.Path(sys.argv[1]);repo=sys.argv[2];es=sys.argv[3:];base='49c09ddd647938657351d35596f18ebc79bb8036'
stage=Q/'suite-fixtures';stage.mkdir(exist_ok=True)
deps=[]
for r in json.loads(next((Q/'inputs').rglob('DEPENDENCIES.json')).read_text())['files']:
 p=r['path']
 if not p.startswith('reference/ocaml/') or '/src/' in p or not p.endswith('.json'):continue
 b=subprocess.check_output(['git','--git-dir='+repo,'show',base+':'+p]);assert hashlib.sha256(b).hexdigest()==r['sha256'] and len(b)==r['bytes'],p
 dest=stage/p.removeprefix('reference/ocaml/');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b);deps.append(dict(path=p,sha256=r['sha256'],bytes=len(b),commit=base))
(Q/'suite-bindings.json').write_text(json.dumps({'files':deps},indent=2)+'\n')
spec=importlib.util.spec_from_file_location('bound_run',Q/'inputs/reference/ocaml/run.py');r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r);r.HERE=stage.resolve()
expected={s['suite']:s for s in json.loads(next((Q/'inputs').rglob('SUITES-SUMMARY.json')).read_text())['suites']}
for name,(gen,n) in r.SUITES.items():
 h=[hashlib.sha256()for _ in es];size=[0]*len(es);count=0;issues=[];diff=[]
 for key,obs,*args in gen({}):
  for o in obs:
   count+=1;xs=[]
   for i,e in enumerate(es):
    try:p=subprocess.run([e,key,o,*args],capture_output=True,timeout=12)
    except subprocess.TimeoutExpired:issues.append([key,o,i,'timeout']);xs.append(None);continue
    xs.append((p.returncode,p.stdout,p.stderr));h[i].update(p.stdout);size[i]+=len(p.stdout)
    if p.returncode or p.stderr or len(p.stdout)>64*1024*1024:issues.append([key,o,i,'incomplete'])
   if any(x!=xs[0]for x in xs):diff.append([key,o])
 want=expected[name];matched=[x.hexdigest()==want['expected_sha256'] and z==want['expected_bytes']for x,z in zip(h,size)]
 print(json.dumps(dict(suite=name,count=count,expected=n,expected_sha=want['expected_sha256'],sha=[x.hexdigest()for x in h],bytes=size,matches=matched,issues=issues,diffs=diff)),flush=True)
