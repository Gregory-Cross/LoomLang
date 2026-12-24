import pathlib, re, subprocess, os, sys,time
q=pathlib.Path('q0583').resolve(); root=q.parent
s=q/'patched/reference/lean'; dirs=[s/'E3',s/'E3-shelf']; out=q/'fresh-olean';out.mkdir(exist_ok=True)
fs={'.'.join(p.relative_to(d).with_suffix('').parts):p for d in dirs for p in d.rglob('*.lean') if '.lake' not in p.parts and p.name!='lakefile.lean' and 'checks' not in p.parts}
seen=set(); env={**os.environ,'LEAN_PATH':str(out)}
def go(n):
 if n in seen:return
 p=fs[n]
 for i in re.findall(r'^import\s+([\w.]+)',p.read_text(),re.M):
  if i in fs:go(i)
 seen.add(n); dest=out/pathlib.Path(*n.split('.')).with_suffix('.olean');dest.parent.mkdir(parents=True,exist_ok=True)
 t=time.monotonic()
 run=subprocess.run([str(root/'q0327/toolchain/lean-4.34.0-linux/bin/lean'),'-j1','-s65536','-o',str(dest),str(p)],cwd=p.parents[len(n.split('.'))-1],env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 print(n,run.returncode,round(time.monotonic()-t,3),flush=True)
 if run.stdout:print(run.stdout[:5000],flush=True)
 if run.returncode or 'warning:' in run.stdout:sys.exit(1)
go('Shelf')
