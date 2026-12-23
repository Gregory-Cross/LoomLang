import pathlib,subprocess,os,resource,re
q=pathlib.Path(__file__).resolve().parents[1];root=q.parent;src=q/'inputs/reference/lean/E3';lean=root/'q0327/toolchain/lean-4.34.0-linux/bin/lean';out=q/'olean';out.mkdir(exist_ok=True)
resource.setrlimit(resource.RLIMIT_AS,(8<<30,8<<30))
env={**os.environ,'LEAN_PATH':str(out),'LEAN_NUM_THREADS':'1'}
done=set()
def build(m):
 if m in done:return
 p=src.joinpath(*m.split('.')).with_suffix('.lean')
 for k in re.findall(r'^import (LoomE3[^\s]*)',p.read_text(),re.M):build(k)
 dest=out.joinpath(*m.split('.')).with_suffix('.olean');dest.parent.mkdir(parents=True,exist_ok=True)
 print('BUILD',m,flush=True)
 subprocess.run([str(lean),'-j1','-s131072','-o',str(dest),str(p.relative_to(src))],cwd=src,env=env,timeout=120,check=True)
 done.add(m)
print(subprocess.check_output([str(lean),'--version']).decode().strip(),flush=True)
build('LoomE3.Programs.Edges')
build('LoomE3.Decode')
