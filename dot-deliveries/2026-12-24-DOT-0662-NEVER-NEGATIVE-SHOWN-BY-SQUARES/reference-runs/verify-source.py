"""Check exact public source bindings, stage regular patch1, compare to existing Linux image sources."""
import sys,pathlib,hashlib,json,re,subprocess,importlib.util,shutil
q=pathlib.Path(sys.argv[1]);t=pathlib.Path(sys.argv[2]); prior=pathlib.Path(sys.argv[3])
manifest=json.loads((q/'public-inputs.json').read_text())
for x in manifest['files']:
 f=q/'inputs'/x['path'];assert f.is_file() and f.stat().st_size==x['bytes'] and hashlib.sha256(f.read_bytes()).hexdigest()==x['sha256'],x['path']
tree=t/'tree';(tree/'reference').mkdir(parents=True);shutil.copytree(q/'inputs/reference/ocaml',tree/'reference/ocaml')
p=(q/'inputs/cloud-deliveries/2026-12-24-last-lines-four/series/1-evaluator.patch').read_bytes()
sections=re.split(b'(?=^diff --git )',p,flags=re.M)
out=b''.join(x for x in sections if x.startswith(b'diff --git a/reference/ocaml/'))
subprocess.run(['patch','-p1','--batch'],input=out,cwd=tree,check=True)
r=tree/'reference/ocaml/run.py';spec=importlib.util.spec_from_file_location('runner',r);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
raw=m.lock_entries(m.SOURCE_LOCK+m.SWITCH_LOCKS['regular'],18)
rawrows=[]
for name,b in raw.items():
 f=r.parent/'src'/('probe_switch_regular.ml' if str(name)=='probe_switch.ml' else str(name))
 assert hashlib.sha256(f.read_bytes()).hexdigest()==b['sha256'] and f.stat().st_size==b['bytes'],str(name)
 rawrows.append({'name':str(name),'bytes':b['bytes'],'sha256':b['sha256']})
out=t/'refbuild';out.mkdir();names=m.stage_sources(out,False,raw);regrows=[]
for n in names:
 f=out/n
 if n in m.REGULAR_SOURCES:
  z,sha=m.REGULAR_SOURCES[n];assert (f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest())==(z,sha),n
 else: assert hashlib.sha256(f.read_bytes()).hexdigest()==raw[pathlib.Path(n)]['sha256'],n
 assert f.read_bytes()==(prior/n).read_bytes(),n
 regrows.append({'name':n,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
image=hashlib.sha256((prior/'evaluator').read_bytes()).hexdigest();assert image=='72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8'
print(json.dumps({'bound_inputs':len(manifest['files']),'raw':rawrows,'regular':regrows,'prior_image_sha256':image}))
