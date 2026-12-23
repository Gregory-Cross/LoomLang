import pathlib,subprocess,importlib.util,hashlib
q=pathlib.Path(__file__).resolve().parents[1];out=q/'peer2';p=next((q/'inputs').glob('dot-deliveries/*0472*/combined-final.patch'))
r=subprocess.run(['patch','-p1','--batch','--fuzz=0','-i',str(p)],cwd=out,text=True,capture_output=True); print(r.stdout,r.returncode);assert r.returncode==0 and 'offset' not in r.stdout and 'fuzz' not in r.stdout
rpath=out/'reference/ocaml/run.py';sp=importlib.util.spec_from_file_location('stager',rpath);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
locks=m.lock_entries(m.SOURCE_LOCK+m.SWITCH_LOCKS['regular'],18)
f=rpath.parent/'src/program.ml';b=f.read_bytes();key=pathlib.Path('program.ml');locks[key]=dict(path=key,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
d=q/'new-prepared/staged';d.mkdir(parents=True,exist_ok=True);m.stage_sources(d,False,locks)
print('candidate program source/staged',hashlib.sha256(b).hexdigest(),hashlib.sha256((d/'program.ml').read_bytes()).hexdigest())
