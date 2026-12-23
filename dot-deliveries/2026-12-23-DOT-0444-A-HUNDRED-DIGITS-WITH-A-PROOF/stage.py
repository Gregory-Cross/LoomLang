"""Stage only sources bound by exact runner SHA in peer 1-pins patch.
Excluded documentation/stream helper hunks carry no independently bound preimage.
"""
import pathlib,re,ast,hashlib,subprocess,json
D=pathlib.Path(__file__).resolve().parent;Q=D.parent;P=next((Q/'inputs/cloud-deliveries').iterdir())/'patches'
G=['git','--git-dir='+str(Q.parent/'public-queue-r4/repo.git')];base='93fdc265e41a1e910689d3c11165d84f41b45463';scratch=Q/'native-src'
H=lambda b:hashlib.sha256(b).hexdigest()
locks={}
def stage(path,digest,n=None):
 raw=subprocess.check_output(G+['show',base+':'+path]);assert H(raw)==digest,(path,H(raw),digest)
 if n is not None:assert len(raw)==n
 out=scratch/path;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(raw);locks[path]=dict(path=path,sha256=digest,bytes=len(raw),commit=base,authority='bound runner source lock / peer patch old hash')
 return raw
runner_hash=re.search(r'^-RUNNER_SHA256 = "([a-f0-9]{64})"',(P/'1-pins.patch').read_text(),re.M).group(1)
r=stage('reference/ocaml/run.py',runner_hash).decode()
a=ast.parse(r);names={s.targets[0].id:ast.literal_eval(s.value) for s in a.body if isinstance(s,ast.Assign) and isinstance(s.targets[0],ast.Name) and s.targets[0].id in {'SOURCE_LOCK','SWITCH_LOCKS','SITE_TABLES','GUARD_SITES'}}
for line in names['SOURCE_LOCK'].splitlines()+[names['SWITCH_LOCKS']['regular']]:
 h,n,name=line.split();stage('reference/ocaml/src/'+('probe_switch_regular.ml' if name=='probe_switch.ml' else name),h,int(n))
for k,(n,h) in names['SITE_TABLES'].items():stage('reference/ocaml/src/'+k+'-sites.json',h,n)
n,h=names['GUARD_SITES'];stage('reference/ocaml/src/guard-sites.json',h,n)
(D/'NATIVE-PREIMAGES.json').write_text(json.dumps(list(locks.values()),indent=2)+'\n')
for name in ('1-bitwise.patch','1-pins.patch','2-mul-and-divmod.patch','2-pins.patch'):
 cmd=['git','apply','--exclude=reference/ocaml/PROGRAM-INPUT.md','--exclude=compiler/m2/development/stream_reference.py',str(P/name)]
 subprocess.run(cmd,cwd=scratch,check=True)
 if 'pins' in name:
  sha=re.search(r'^\+RUNNER_SHA256 = "([a-f0-9]{64})"',(P/name).read_text(),re.M).group(1);assert H((scratch/'reference/ocaml/run.py').read_bytes())==sha
print('exact preimages staged:',len(locks),'runner postimage',H((scratch/'reference/ocaml/run.py').read_bytes()))
