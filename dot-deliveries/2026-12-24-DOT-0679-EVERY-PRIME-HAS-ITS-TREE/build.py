import pathlib,json,hashlib,re,subprocess,sys,os,shutil
R=pathlib.Path.cwd(); Q=R/'q0679'; W=pathlib.Path((Q/'workpath').read_text().strip())
manifest=json.loads((Q/'public-inputs.json').read_text())
def collect(x):
 if isinstance(x,list):
  for y in x:yield from collect(y)
 elif isinstance(x,dict):
  if 'path' in x and 'sha256' in x:yield x
  else:
   for y in x.values():yield from collect(y)
by={x['path']:x['sha256'] for x in collect(manifest)}
roots=['reference/lean/E3','reference/lean/E3-shelf']
def source(m):
 rel=m.replace('.','/')+'.lean'
 if (W/rel).is_file():return W/rel
 for r in roots:
  s=r+'/'+rel;p=Q/'inputs'/s
  if p.is_file():
   h=hashlib.sha256(p.read_bytes()).hexdigest()
   assert h==by[s],s
   out=W/rel;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,out)
   with (Q/'delivery'/'INPUTS.txt').open('a') as f:f.write(h+' '+s+'\n')
   return out
 return None
L=R/'q0327/toolchain/lean-4.34.0-linux/bin/lean'
env={**os.environ,'LEAN_PATH':str(W/'olean'),'LEAN_NUM_THREADS':'1'}
done=set()
lead=pathlib.Path((R/'q0674/code-workpath').read_text().strip())
cache=pathlib.Path((R/'q0663/workpath').read_text().strip())
env['LEAN_PATH']=str(W/'olean')+':'+str(lead/'olean')+':'+str(cache/'olean')

def build(m):
 if m in done:return
 p=source(m)
 if p is None:return
 for dep in re.findall(r'^import ([A-Za-z0-9_.]+)',p.read_text(),re.M): build(dep)
 o=W/'olean'/pathlib.Path(*m.split('.')).with_suffix('.olean');o.parent.mkdir(parents=True,exist_ok=True)
 for root in (lead,cache):
  rel=pathlib.Path(*m.split('.')).with_suffix('.lean')
  old=next((root/r/rel for r in ('','E3','E3-shelf') if (root/r/rel).is_file()),None)
  cached=root/'olean'/rel.with_suffix('.olean')
  if old and cached.is_file() and old.read_bytes()==p.read_bytes():
   print('reuse exact source',m,root,flush=True)
   shutil.copyfile(cached,o)
   done.add(m);return
 if o.exists() and o.stat().st_mtime>=p.stat().st_mtime:
  done.add(m);return
 print(m,flush=True)
 subprocess.run(['flock','-w','180',str(R/'loom-workshop-r5/build.lock'),'bash','-c','ulimit -v 8388608; exec timeout 150 "$@"','_',str(L),'-j1','-s65536','-o',str(o),str(p)],env=env,cwd=W,check=True)
 done.add(m)
for m in sys.argv[1:]:build(m)
