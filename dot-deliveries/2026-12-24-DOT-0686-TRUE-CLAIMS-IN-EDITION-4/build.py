import pathlib,sys,re,hashlib,subprocess,os,shutil
R=pathlib.Path.cwd(); Q=R/'q0686'; W=pathlib.Path((Q/'workpath').read_text().strip());O=W/'olean';O.mkdir(exist_ok=True)
roots=[W/'lean',W/'E3-shelf',W/'E4-shelf',W/'E3',W/'E4']
caches=[]
for c in ('q0680/workpath','q0674/code-workpath','q0674/workpath'):
 path=R/c
 if path.is_file():
  x=pathlib.Path(path.read_text().strip());caches.append((x/'olean',[x,x/'E3',x/'E4',x/'E3-shelf',x/'E4-shelf',x/'lean']))
x=pathlib.Path('/tmp/q0683-pell')
if (x/'olean').exists():
 caches.append((x/'olean',[x/'lean',x/'patch/reference/lean/E3-shelf',x/'patch/reference/lean/E4-shelf',R/'q0683/inputs/reference/lean/E3-shelf',R/'q0683/inputs/reference/lean/E3',R/'q0683/inputs/reference/lean/E4']))
L=R/'q0327/toolchain/lean-4.34.0-linux/bin/lean';env=dict(os.environ,LEAN_PATH=str(O),LEAN_NUM_THREADS='1')
done=set()
def build(n):
 if n in done:return
 rel=n.replace('.','/')+'.lean';root=next((x for x in roots if (x/rel).is_file()),None)
 if root is None:
  if n.split('.')[0] in ('Lean','Init','Std'):return
  raise ValueError('missing '+n)
 p=root/rel
 for dep in re.findall(r'^import ([A-Za-z0-9_.]+)',p.read_text(),re.M):build(dep)
 out=O/(n.replace('.','/')+'.olean');out.parent.mkdir(parents=True,exist_ok=True)
 if out.exists() and out.stat().st_mtime>=p.stat().st_mtime:done.add(n);return
 for co,rs in caches:
  cached=co/(n.replace('.','/')+'.olean')
  old=next((x/rel for x in rs if (x/rel).is_file()),None)
  if cached.is_file() and old and old.read_bytes()==p.read_bytes():
   shutil.copyfile(cached,out);print('REUSE exact source',n,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True);done.add(n);return
 print('BUILD',n,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
 subprocess.run(['flock','-w','180',str(R/'loom-workshop-r5/build.lock'),'bash','-c','ulimit -v 8388608; exec timeout 150 "$@"','_',str(L),'-j1','-s65536','-o',str(out),str(p)],cwd=root,env=env,check=True)
 done.add(n)
for n in sys.argv[1:]:build(n)
