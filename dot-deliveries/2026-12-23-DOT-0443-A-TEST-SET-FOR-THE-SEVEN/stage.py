import pathlib,subprocess,json,hashlib
q=pathlib.Path('.'); d=next(q.glob('inputs/dot-deliveries/*0436*')); src=q/'buildtree'; src.mkdir(exist_ok=True)
lock=json.loads((d/'EXTRA-SOURCE-BINDINGS.json').read_text())
for x in lock:
 p=x['path']; h=x['sha256']; b=subprocess.check_output(['git','--git-dir=../public-queue-r4/repo.git','show',x['commit']+':'+p]); assert hashlib.sha256(b).hexdigest()==h
 f=src/p; f.parent.mkdir(parents=True,exist_ok=True); f.write_bytes(b)
p=next(q.glob('inputs/cloud-deliveries/*seven-in*/patches'))
for f in sorted(p.glob('*.patch')):
 print(f.name,flush=True)
 subprocess.run(['git','apply','--check','--exclude=compiler/m2/development/stream_reference.py',str(f.resolve())],cwd=src,check=True)
 subprocess.run(['git','apply','--exclude=compiler/m2/development/stream_reference.py',str(f.resolve())],cwd=src,check=True)
# 3-text is documentary, may have an unbound intermediate predecessor; attempt only exact matching admitted preimage
f=next(q.glob('inputs/cloud-deliveries/*review-of-seven*/patches/3-text.patch'))
r=subprocess.run(['git','apply','--check',str(f.resolve())],cwd=src)
print('3-text check',r.returncode,'(documentation only)')
if not r.returncode: subprocess.run(['git','apply',str(f.resolve())],cwd=src,check=True)
(q/'delivery'/'EXTRA-SOURCE-BINDINGS.json').write_text(json.dumps(lock,indent=2)+'\n')
(q/'delivery'/'PATCHED-SOURCE-BINDINGS.json').write_text(json.dumps([{'path':str(f.relative_to(src)),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size} for f in sorted(src.rglob('*')) if f.is_file()],indent=2)+'\n')
